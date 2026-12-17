#!/usr/bin/env python3
"""cli.py — Command-line information and platform tools for AgentDeep."""

import argparse
import json
from core.version import get_version, list_versions, check_migration_path
from core.platform import detect_platform
from core.i18n import LANGS, set_language, t
from web.app import render_dashboard_html


def main() -> int:
    parser = argparse.ArgumentParser(description="AgentDeep command-line utilities")
    parser.add_argument("--version", action="store_true", help="Print current version")
    parser.add_argument("--versions", action="store_true", help="List internal capability generations")
    parser.add_argument("--platform", action="store_true", help="Show detected platform info as JSON")
    parser.add_argument("--lang", type=str, default="ms", help="Set UI language (20 supported)")
    parser.add_argument("--migrate-from", type=int, default=None, help="Show internal capability migration steps")
    parser.add_argument("--export-dashboard", type=str, default=None, help="Write HTML dashboard to file")
    args = parser.parse_args()

    set_language(args.lang)
    if args.version:
        print(f"AgentDeep {get_version()}")
        return 0
    if args.platform:
        print(json.dumps(detect_platform().to_dict(), indent=2))
        return 0
    if args.migrate_from is not None:
        for step in check_migration_path(args.migrate_from):
            print(step)
        return 0
    if args.export_dashboard:
        from pathlib import Path
        out = Path(args.export_dashboard)
        out.write_text(render_dashboard_html(), encoding="utf-8")
        print(f"Dashboard written to {out}")
        return 0
    if args.versions:
        print(f"AgentDeep {get_version()} — internal capability generations")
        for info in list_versions():
            print(f"  v{info.major} [{info.codename}] — {info.title}")
        return 0

    print(t("welcome"))
    print(f"Supported languages ({len(LANGS)}): {', '.join(LANGS.keys())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
