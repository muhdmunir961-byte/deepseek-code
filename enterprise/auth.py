#!/usr/bin/env python3
"""auth.py — PBKDF2 password hashing and HMAC-SHA256 signed tokens."""

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Dict, Any, Optional


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    raw_salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), raw_salt, 100_000)
    return f"{base64.b64encode(raw_salt).decode()}${base64.b64encode(digest).decode()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_b64, digest_b64 = stored.split("$", 1)
        expected = hash_password(password, base64.b64decode(salt_b64))
        return hmac.compare_digest(expected, stored)
    except ValueError:
        return False


def sign_token(payload: Dict[str, Any], secret: str, ttl_seconds: int = 3600) -> str:
    body = dict(payload)
    body["exp"] = int(time.time()) + ttl_seconds
    raw = base64.urlsafe_b64encode(json.dumps(body, sort_keys=True).encode("utf-8")).decode()
    sig = hmac.new(secret.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"


def verify_token(token: str, secret: str) -> Optional[Dict[str, Any]]:
    try:
        raw, sig = token.split(".", 1)
        expected = hmac.new(secret.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        payload = json.loads(base64.urlsafe_b64decode(raw.encode("utf-8")).decode("utf-8"))
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None
