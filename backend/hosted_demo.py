"""Bounded browser-carried state for FICTIONAL serverless demos.

The signed cookie preserves a small exercise across independent function instances.
It is not confidential, durable storage, real authentication, or a forensic audit.
No server-side SQLite file survives a request. Concurrent tabs use last-write-wins.
"""
import base64
import hashlib
import hmac
import json
import time
import zlib
from . import sessions, store

COOKIE = 'aquasight_demo_state'
MAX_TOKEN = 3500
MAX_DECODED = 65536
TABLES = {
    'incidents': ('id','location','title','description','severity','status','reporter','category','assigned_team','created_at','updated_at'),
    'history': ('id','incident_id','action','actor','at','detail','from_status','to_status'),
    'warnings': ('id','incident_id','headline','body','status','created_at','approved_at'),
    'resources': ('id','name','location','type','status','updated_at'),
}


class DemoStateError(ValueError):
    pass


def restore(token, session):
    if not token:
        return
    try:
        if len(token) > MAX_TOKEN:
            raise ValueError()
        encoded, signature = token.split('.')
        expected = hmac.new(sessions.secret(), b'demo-state-v1:' + encoded.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature):
            raise ValueError()
        compressed = base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4))
        decoder = zlib.decompressobj()
        raw = decoder.decompress(compressed, MAX_DECODED + 1)
        if len(raw) > MAX_DECODED or decoder.unconsumed_tail or not decoder.eof or decoder.unused_data:
            raise ValueError()
        data = json.loads(raw)
        if data['v'] != 1 or data['sid'] != session['sid'] or data['exp'] != session['exp'] or data['exp'] < time.time():
            raise ValueError()
        tables = data['tables']
        if set(tables) != set(TABLES):
            raise ValueError()
        with store.connect() as db:
            for table, columns in TABLES.items():
                rows = tables[table]
                if not isinstance(rows, list) or len(rows) > 100:
                    raise ValueError()
                if any(not isinstance(r, list) or len(r) != len(columns) for r in rows):
                    raise ValueError()
                db.execute(f'DELETE FROM {table}')
                db.executemany(f'INSERT INTO {table} ({",".join(columns)}) VALUES ({",".join("?" for _ in columns)})', rows)
    except (ValueError, KeyError, TypeError, zlib.error, UnicodeError) as exc:
        raise DemoStateError('Demo state is invalid or expired. Clear this site’s cookies to start a new fictional exercise.') from None


def encode(session):
    with store.connect() as db:
        # Bound the simulation history, not a real operational audit log.
        db.execute('DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY id DESC LIMIT 50)')
        tables = {name: [list(r) for r in db.execute(f'SELECT {",".join(columns)} FROM {name} ORDER BY id')]
                  for name, columns in TABLES.items()}
    if len(tables['incidents']) > 12 or len(tables['warnings']) > 12:
        raise DemoStateError('This fictional exercise is full. Reset the demo before adding more records.')
    raw = json.dumps({'v': 1, 'sid': session['sid'], 'exp': session['exp'], 'tables': tables}, separators=(',', ':')).encode()
    if len(raw) > MAX_DECODED:
        raise DemoStateError('This fictional exercise is full. Reset the demo to continue.')
    encoded = base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode().rstrip('=')
    signature = hmac.new(sessions.secret(), b'demo-state-v1:' + encoded.encode(), hashlib.sha256).hexdigest()
    result = encoded + '.' + signature
    if len(result) > MAX_TOKEN:
        raise DemoStateError('This fictional exercise is full. Reset the demo to continue.')
    return result
