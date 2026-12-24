"""Ephemeral *demo-only* browser identities. This is not production authentication.

Each signed, HttpOnly browser session selects one disposable sandbox and can
assume defined demonstration roles. Never use it with real operational data.
"""
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import time
import uuid
from .hosting import signing_key

ROOT = Path(__file__).resolve().parents[1]
SECRET_FILE = ROOT / 'runtime' / '.sandbox_signing_key'
COOKIE = 'aquasight_demo_session'
TTL = 12 * 60 * 60
ROLES = {'citizen', 'verification', 'dispatcher', 'field', 'admin', 'observer'}


def secret():
    configured = signing_key()
    if configured:
        return configured
    SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SECRET_FILE.exists():
        try:
            fd = os.open(SECRET_FILE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'wb') as file:
                file.write(secrets.token_bytes(32))
        except FileExistsError:
            pass
    return SECRET_FILE.read_bytes()


def create(role='observer', sandbox=None):
    if role not in ROLES:
        raise ValueError('Unknown demonstration role')
    return {'sid': sandbox or str(uuid.uuid4()), 'role': role, 'csrf': secrets.token_urlsafe(24), 'exp': int(time.time()) + TTL}


def sign(value):
    encoded = base64.urlsafe_b64encode(json.dumps(value, separators=(',', ':')).encode()).decode().rstrip('=')
    signature = hmac.new(secret(), encoded.encode(), hashlib.sha256).hexdigest()
    return encoded + '.' + signature


def verify(token):
    try:
        if not isinstance(token, str) or len(token) > 2048:
            return None
        encoded, signature = token.split('.', 1)
        expected = hmac.new(secret(), encoded.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            return None
        payload = json.loads(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
        uuid.UUID(payload['sid'])
        if payload['role'] not in ROLES or payload['exp'] < time.time() or not isinstance(payload['csrf'], str):
            return None
        return payload
    except (ValueError, TypeError, KeyError, UnicodeError, AttributeError):
        return None
