#!/usr/bin/env python3
"""scraper.py — DeepSeek Web Scraper dengan CLEAN output."""

import os, json, time, asyncio, subprocess, urllib.request, urllib.parse, threading, re
from pathlib import Path
from typing import AsyncGenerator, Dict, Any, Optional, List
import websockets

from .base import BaseProvider, ProviderConfig, StreamChunk


class DeepSeekScraper(BaseProvider):
    """Scraper dengan clean output — tiada TOOL blocks dalam app."""

    _port = 9222
    _url = "https://chat.deepseek.com/"
    _profile = os.path.expanduser("~/.chromium_agentdeep")
    _cookies_file = os.path.join(_profile, "ds_cookies.json")
    _cancel = {"flag": False}
    _tab_lock = threading.Lock()
    _sem = threading.Semaphore(2)

    MARKDOWN_SEL = [
        ".ds-markdown", '[class*="markdown"]', '[class*="Markdown"]',
        '.message-content', '[data-message-content]'
    ]

    async def initialize(self) -> bool:
        try:
            self._ensure_chrome()
            self._ready = True
            return True
        except Exception:
            self._ready = False
            return False

    def _ensure_chrome(self):
        if self._is_up(): return
        os.makedirs(self._profile, exist_ok=True)
        for p in ("SingletonLock", "SingletonSocket", "SingletonCookie"):
            try: Path(self._profile, p).unlink(missing_ok=True)
            except Exception: pass

        args = [
            "chromium-browser", f"--remote-debugging-port={self._port}",
            "--remote-allow-origins=*", f"--user-data-dir={self._profile}",
            "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
            "--disable-blink-features=AutomationControlled",
            "--no-first-run", "--no-default-browser-check",
            "--headless=new", "--window-size=1280,900", self._url,
        ]
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

        for _ in range(80):
            time.sleep(0.5)
            if self._is_up():
                time.sleep(1)
                return
        raise RuntimeError("CHROME_FAILED")

    def _is_up(self) -> bool:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json/version", timeout=1) as r:
                return r.status == 200
        except Exception: return False

    def _get_ws(self):
        for _ in range(30):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json", timeout=2) as r:
                    tabs = json.loads(r.read())
                pages = [t for t in tabs if t.get("type") == "page"]
                for t in pages:
                    if "deepseek.com" in t.get("url", ""):
                        return t["webSocketDebuggerUrl"], t.get("id")
                if pages:
                    return pages[0]["webSocketDebuggerUrl"], pages[0].get("id")
            except Exception: pass
            time.sleep(0.5)
        raise RuntimeError("NO_TAB")

    class _CDP:
        def __init__(self, ws):
            self.ws = ws
            self._id = 0

        async def send(self, method, params=None):
            self._id += 1
            mid = self._id
            await self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(await self.ws.recv())
                if msg.get("id") == mid:
                    if "error" in msg: raise RuntimeError(msg["error"])
                    return msg.get("result", {})

        async def eval(self, expr):
            r = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
            return r.get("result", {}).get("value")

    async def ask(self, prompt: str, **kw) -> AsyncGenerator[StreamChunk, None]:
        """Main ask dengan CLEAN output — tool calls dihandle internally."""
        deep_think = kw.get("deep_think", False)
        search = kw.get("search", False)
        fresh = kw.get("fresh", True)

        self._ensure_chrome()
        self._cancel["flag"] = False

        self._tab_lock.acquire()
        try:
            ws_url, _ = self._get_ws()

            async with websockets.connect(ws_url, max_size=16*1024*1024) as ws:
                cdp = self._CDP(ws)

                # Prepare page
                await self._prepare(cdp, deep_think, search, fresh)

                # Get state before
                md_js = self._md_js()
                before = await cdp.eval(md_js) or {"count": 0, "text": ""}
                prev_count = int(before.get("count", 0))
                prev_text = before.get("text", "")

                # Insert prompt
                safe = json.dumps(prompt)
                inserted = await cdp.eval(f"""
                    (() => {{
                        const payload = {safe};
                        const ta = document.querySelector('textarea');
                        if (ta) {{
                            ta.focus();
                            const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                            setter.call(ta, payload);
                            ta.dispatchEvent(new Event('input', {{bubbles: true}}));
                            return 'ta';
                        }}
                        const ce = document.querySelector('[contenteditable="true"]');
                        if (ce) {{
                            ce.focus();
                            ce.innerText = payload;
                            ce.dispatchEvent(new InputEvent('input', {{bubbles: true, inputType: 'insertText', data: payload}}));
                            return 'ce';
                        }}
                        return 'none';
                    }})()
                """)

                await asyncio.sleep(0.3)

                # Send
                if inserted == "ce":
                    await cdp.eval("""
                        (() => {
                            const b = Array.from(document.querySelectorAll('button'))
                                .find(x => /send|发送/i.test((x.innerText||'') + (x.getAttribute('aria-label')||'')));
                            if (b) b.click();
                        })()
                    """)
                else:
                    await cdp.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})
                    await cdp.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})

                # Stream response
                last_content = ""
                last_think = ""
                stable = 0
                start = time.time()
                started = False
                seen_new = False
                full_response = ""

                while True:
                    if self._cancel["flag"]:
                        await cdp.eval("""
                            (() => {
                                const b = Array.from(document.querySelectorAll('button'))
                                    .find(x => /stop|停止/i.test((x.innerText||'') + (x.getAttribute('aria-label')||'')));
                                if (b) b.click();
                            })()
                        """)
                        await asyncio.sleep(0.4)
                        yield StreamChunk(type="error", content="INTERRUPTED")
                        return

                    await asyncio.sleep(0.15)

                    state = await cdp.eval(f"""
                        (() => {{
                            const md = {md_js};
                            let think = '';
                            const th = document.querySelectorAll('[class*="think"], [class*="reasoning"]');
                            if (th.length) think = th[th.length - 1].innerText;
                            const stop = Array.from(document.querySelectorAll('button, [role="button"]'))
                                .some(x => /stop|停止/i.test((x.innerText||'') + (x.getAttribute('aria-label')||'') + (x.title||'') + (x.className||'')));
                            const cap = Array.from(document.querySelectorAll('iframe')).some(f => /hcaptcha|recaptcha|turnstile|captcha/i.test((f.src||'') + (f.title||''))) ||
                                        /tap the animal|verify you are human|complete the captcha/i.test((document.body && document.body.innerText) || '');
                            return {{count: md.count || 0, content: md.text || '', think: think || '', generating: stop, captcha: cap}};
                        }})()
                    """) or {}

                    if state.get("captcha"):
                        yield StreamChunk(type="error", content="CAPTCHA_REQUIRED")
                        return

                    count = int(state.get("count", 0))
                    content = state.get("content", "")
                    think = state.get("think", "")
                    generating = state.get("generating", False)

                    if not seen_new:
                        if count > prev_count or generating or (think and think.strip()) or (content and content != prev_text):
                            seen_new = True
                        else:
                            continue

                    if think != last_think:
                        last_think = think
                        yield StreamChunk(type="think", content=think)

                    if content != last_content:
                        if content.startswith(last_content):
                            delta = content[len(last_content):]
                            last_content = content
                            full_response = content
                            if delta:
                                yield StreamChunk(type="delta", content=delta)
                        else:
                            last_content = content
                            full_response = content
                            yield StreamChunk(type="content", content=content)
                        started = True
                        stable = 0
                    elif started and not generating:
                        stable += 1
                        if stable >= 6:
                            break
                    elif started and generating:
                        stable = 0

                    # Timeout check
                    if time.time() - start > 300:  # 5 min max
                        break

                # Save session
                await self._save_session(cdp)

                # Check for continuation
                needs_continue = self._needs_continue(full_response)
                yield StreamChunk(type="final", content=full_response, metadata={"needs_continue": needs_continue})
                yield StreamChunk(type="think_final", content=last_think)

        finally:
            self._tab_lock.release()

    def _needs_continue(self, response: str) -> bool:
        """Check jika response perlu continuation."""
        if not response: return False

        # Check for incomplete patterns
        incomplete = [
            r"```\w*\s*$",
            r"<<<TOOL>>>\s*$",
            r"\{\s*$",
            r"\[\s*$",
        ]

        for pat in incomplete:
            if re.search(pat, response):
                return True

        # Check for truncation indicators
        trunc_indicators = [
            "...(continued)", "[continued]", "to be continued",
            "sambung", "bersambung", "continue", "lanjut",
        ]

        response_lower = response.lower()
        for ind in trunc_indicators:
            if ind in response_lower:
                return True

        # Check if ends abruptly
        last_200 = response[-200:].strip()
        if last_200 and not any(last_200.endswith(c) for c in [".", "!", "?", ":", "```", ")", "]", "}"]):
            return True

        return False

    async def _prepare(self, cdp, deep_think, search, fresh):
        await cdp.send("Runtime.enable")
        await cdp.send("Page.enable")
        await self._load_session(cdp)

        try:
            url = await cdp.eval("location.href")
        except Exception:
            url = ""

        if "chat.deepseek.com" not in (url or ""):
            await cdp.send("Page.navigate", {"url": self._url})
            fresh = False

        if fresh:
            clicked = await cdp.eval("""
                (() => {
                    const btns = Array.from(document.querySelectorAll('button, a, div[role="button"]'));
                    const b = btns.find(x => /new chat|新对话|开启新对话|new conversation/i.test((x.innerText||'').trim()));
                    if (b) { b.click(); return true; }
                    return false;
                })()
            """)
            if not clicked:
                await cdp.send("Page.navigate", {"url": self._url})
            await asyncio.sleep(0.4)

        # Wait ready
        deadline = time.time() + 60
        while time.time() < deadline:
            await asyncio.sleep(0.5)
            state = await cdp.eval("""
                (() => {
                    const href = location.href || '';
                    if (/sign_in|login/i.test(href) || document.querySelector('input[type="password"]')) return 'login';
                    if (document.querySelector('iframe[src*="hcaptcha"], iframe[src*="recaptcha"], iframe[src*="turnstile"], .h-captcha, .g-recaptcha')) return 'captcha';
                    if (document.querySelector('textarea, [contenteditable="true"]')) return 'ready';
                    return 'loading';
                })()
            """)
            if state == "login": raise RuntimeError("LOGIN_REQUIRED")
            if state == "captcha": raise RuntimeError("CAPTCHA_REQUIRED")
            if state == "ready": break

        # Set toggles
        await self._toggle(cdp, "DeepThink|深度思考", deep_think)
        await self._toggle(cdp, "^Search$|联网搜索", search)

    async def _toggle(self, cdp, rx, want):
        if want is None: return
        await cdp.eval(f"""
            (() => {{
                const rx = /{rx}/i;
                const btns = Array.from(document.querySelectorAll('button, div[role="button"], label'));
                const b = btns.find(x => rx.test((x.innerText || '').trim()));
                if (!b) return;
                const active = /(active|selected|checked|blue|enabled)/i.test(b.className) ||
                               b.getAttribute('aria-pressed') === 'true' ||
                               b.getAttribute('data-state') === 'on';
                if (active !== {str(bool(want)).lower()}) b.click();
            }})()
        """)

    def _md_js(self):
        sels = ",".join(self.MARKDOWN_SEL)
        return f"""
            (() => {{
                const sels = '{sels}'.split(',');
                for (const s of sels) {{
                    const els = document.querySelectorAll(s);
                    if (els.length) {{
                        return {{ count: els.length, text: els[els.length - 1].innerText || '' }};
                    }}
                }}
                return {{ count: 0, text: '' }};
            }})()
        """

    async def _save_session(self, cdp):
        try:
            await cdp.send("Network.enable")
            r = await cdp.send("Network.getAllCookies")
            ls = await cdp.eval("JSON.stringify(localStorage)")
            os.makedirs(os.path.dirname(self._cookies_file), exist_ok=True)
            Path(self._cookies_file).write_text(json.dumps({
                "cookies": r.get("cookies", []),
                "localStorage": ls or "{}",
            }))
        except Exception: pass

    async def _load_session(self, cdp):
        try:
            if not Path(self._cookies_file).exists(): return
            data = json.loads(Path(self._cookies_file).read_text())
            await cdp.send("Network.enable")
            if data.get("cookies"):
                await cdp.send("Network.setCookies", {"cookies": data["cookies"]})
            if data.get("localStorage"):
                js = f"""(() => {{ const d = JSON.parse({json.dumps(data['localStorage'])}); for (const k in d) localStorage.setItem(k, d[k]); }})()"""
                await cdp.eval(js)
        except Exception: pass

    async def health_check(self):
        chrome = self._is_up()
        login = None
        if chrome:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json", timeout=2) as r:
                    tabs = json.loads(r.read())
                    for t in tabs:
                        if "deepseek.com" in t.get("url", ""):
                            login = True
                            break
            except Exception: pass
        return {"ready": self._ready, "chrome": chrome, "login": login}

    async def list_models(self):
        return ["deepseek-chat", "deepseek-coder", "deepseek-reasoner"]

    def stop(self):
        subprocess.run(["pkill", "-f", "chromium-browser"], check=False)

    def cancel(self):
        self._cancel["flag"] = True
