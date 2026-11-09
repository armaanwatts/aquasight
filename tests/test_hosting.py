"""Offline hosting regressions; no real credentials or external services."""
import asyncio
import json
import secrets
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from backend import hosted_demo, hosting, store
from backend.security import SecurityBoundary


@pytest.fixture
def hosted(monkeypatch, tmp_path):
    monkeypatch.setenv('AQUASIGHT_HOSTED_DEMO', 'true')
    monkeypatch.setenv('AQUASIGHT_SESSION_SECRET', secrets.token_urlsafe(48))
    # Any accidental fallback to local disk will show up in this directory.
    monkeypatch.setattr(store, 'SANDBOX_ROOT', tmp_path / 'should-stay-empty')
    with TestClient(app, base_url='https://testserver') as client:
        yield client, tmp_path


def test_hosted_requires_stable_secret(monkeypatch):
    monkeypatch.setenv('AQUASIGHT_HOSTED_DEMO', 'true')
    monkeypatch.delenv('AQUASIGHT_SESSION_SECRET', raising=False)
    with pytest.raises(RuntimeError, match='at least 32 bytes'):
        hosting.signing_key()


def test_hosted_workflow_survives_independent_requests_and_instances(hosted):
    client, directory = hosted
    session = client.get('/api/v1/demo/session').json()
    assert 'signed browser cookie' in session['storage']

    def post(path, data):
        result = client.post('/api/v1/demo/' + path, json=data, headers={'x-demo-csrf': session['csrf']})
        assert result.status_code == 200, result.text
        return result.json()

    def switch(role):
        session.update(post('session/role', {'role': role}))

    switch('citizen')
    report = post('incidents', {'location': 'Powai', 'title': 'Fictional test exercise',
                'description': 'Fictional waterlogging for the hosted demo only', 'severity': 'High'})
    key = report['id']
    # A brand-new client/worker has no local database, only the signed browser cookies.
    with TestClient(app, base_url='https://testserver', cookies=client.cookies) as second_worker:
        assert key in {r['id'] for r in second_worker.get('/api/v1/demo/incidents').json()['items']}
    switch('verification')
    post(f'incidents/{key}/review', {'approved': True})
    switch('dispatcher')
    post(f'incidents/{key}/assign', {'team_id': 'TEAM-01'})
    switch('field')
    for status in ('en_route', 'on_site', 'resolved'):
        post(f'incidents/{key}/progress', {'status': status})
    records = client.get('/api/v1/demo/incidents').json()['items']
    assert next(r for r in records if r['id'] == key)['status'] == 'resolved'
    assert len(client.get('/api/v1/demo/history', params={'incident_id': key}).json()['items']) == 6
    switch('admin')
    post('reset', {})
    assert len(client.get('/api/v1/demo/incidents').json()['items']) == 3
    assert not (directory / 'should-stay-empty').exists()
    assert store.request_database.get() is None


def test_hosted_cookie_flags_isolation_and_tamper(hosted):
    client, _ = hosted
    response = client.get('/api/v1/demo/session')
    cookies = response.headers.get_list('set-cookie')
    assert len(cookies) == 2
    assert all('HttpOnly' in c and 'Secure' in c and 'SameSite=strict' in c for c in cookies)
    assert all(len(c) < 4096 for c in cookies)
    with TestClient(app, base_url='https://testserver') as stranger:
        stranger.get('/api/v1/demo/session')
        # Correctly signed state from a different session must still fail.
        stranger.cookies.set(hosted_demo.COOKIE, client.cookies.get(hosted_demo.COOKIE), domain='testserver.local', path='/api/v1/demo')
        assert stranger.get('/api/v1/demo/incidents').status_code == 409
    client.cookies.set(hosted_demo.COOKIE, 'tampered.signature', domain='testserver.local', path='/api/v1/demo')
    assert client.get('/api/v1/demo/incidents').status_code == 409


def test_hosted_csrf_and_cross_origin_still_required(hosted):
    client, _ = hosted
    session = client.get('/api/v1/demo/session').json()
    assert client.post('/api/v1/demo/reset', json={}).status_code == 403
    assert client.post('/api/v1/demo/session/role', json={'role': 'admin'},
                       headers={'x-demo-csrf': session['csrf'], 'origin': 'https://other.invalid'}).status_code == 403


def test_hosted_full_exercise_preserves_previous_state(hosted):
    client, _ = hosted
    session = client.get('/api/v1/demo/session').json()
    role = client.post('/api/v1/demo/session/role', json={'role': 'citizen'}, headers={'x-demo-csrf': session['csrf']}).json()
    headers = {'x-demo-csrf': role['csrf']}
    for i in range(9):
        result = client.post('/api/v1/demo/incidents', headers=headers,
                             json={'location': 'Powai', 'title': f'Fictional test case {i}',
                                   'description': 'Synthetic test waterlogging only', 'severity': 'Low'})
        assert result.status_code == 200
    result = client.post('/api/v1/demo/incidents', headers=headers,
                         json={'location': 'Powai', 'title': 'Fictional excess case',
                               'description': 'Synthetic excess test only', 'severity': 'Low'})
    assert result.status_code == 413
    assert len(client.get('/api/v1/demo/incidents').json()['items']) == 12


def test_headers_body_limit_readiness_and_unknown_page():
    with TestClient(app, base_url='https://testserver') as client:
        response = client.get('/citizen')
        assert response.headers['x-content-type-options'] == 'nosniff'
        assert "frame-ancestors 'none'" in response.headers['content-security-policy']
        assert response.headers['strict-transport-security'] == 'max-age=31536000'
        assert response.headers['cache-control'] == 'no-cache'
        assert len(response.headers['x-request-id']) == 32
        assert client.get('/health/ready').json() == {'ready': True, 'emergency_use_approved': False}
        assert client.get('/about').status_code == 200
        assert client.get('/not-a-real-page').status_code == 404
        assert client.post('/api/v1/demo/incidents', content='x' * 16385).status_code == 413
        assert client.get('/sw.js').headers['cache-control'] == 'no-store'


def test_chunked_body_limit_precedes_application():
    called, messages = [], []
    async def downstream(scope, receive, send):
        called.append(True)
    chunks = [{'type': 'http.request', 'body': b'x' * 9000, 'more_body': True},
              {'type': 'http.request', 'body': b'x' * 9000, 'more_body': False}]
    async def receive():
        return chunks.pop(0)
    async def send(message):
        messages.append(message)
    asyncio.run(SecurityBoundary(downstream)({'type': 'http', 'method': 'POST', 'path': '/api/v1/demo/reset'}, receive, send))
    assert messages[0]['status'] == 413
    assert not called


def test_unhandled_errors_are_sanitized_and_have_security_headers(caplog):
    messages = []
    async def downstream(scope, receive, send):
        raise RuntimeError('sensitive-upstream-text-must-not-escape')
    async def receive():
        return {'type': 'http.request', 'body': b''}
    async def send(message):
        messages.append(message)
    asyncio.run(SecurityBoundary(downstream)({'type': 'http', 'method': 'GET', 'path': '/health'}, receive, send))
    assert messages[0]['status'] == 500
    assert dict(messages[0]['headers'])[b'x-content-type-options'] == b'nosniff'
    assert b'sensitive-upstream' not in messages[1]['body']
    assert 'sensitive-upstream' not in caplog.text


def test_health_does_not_poll_providers(monkeypatch):
    from backend.live.routes import service
    for adapter in service.adapters:
        monkeypatch.setattr(adapter, 'enabled', True)
        monkeypatch.setattr(adapter, 'fetch', lambda: pytest.fail('Health must not contact a weather service'))
    with TestClient(app) as client:
        result = client.get('/api/v1/public/providers/health')
        assert result.status_code == 200
        assert result.json()['demo_records_included'] is False


def test_cdn_cache_cannot_outlive_model_freshness(monkeypatch):
    from backend.live.routes import service
    monkeypatch.setattr(service, 'project', lambda place: {
        'weather': {'status': 'current', 'max_age_seconds': 100, 'age_seconds': 98}})
    with TestClient(app) as client:
        response = client.get('/api/v1/public/neighborhoods/Powai')
        assert response.headers['Vercel-CDN-Cache-Control'] == 'public, s-maxage=1'
        assert response.headers['cache-control'] == 'no-store'


def test_authenticated_compressed_state_still_has_decode_limit(hosted):
    import base64
    import hashlib
    import hmac
    import zlib
    from backend import sessions
    client, _ = hosted
    client.get('/api/v1/demo/session')
    encoded = base64.urlsafe_b64encode(zlib.compress(b'x' * (hosted_demo.MAX_DECODED + 1))).decode().rstrip('=')
    signature = hmac.new(sessions.secret(), b'demo-state-v1:' + encoded.encode(), hashlib.sha256).hexdigest()
    client.cookies.set(hosted_demo.COOKIE, encoded + '.' + signature, domain='testserver.local', path='/api/v1/demo')
    assert client.get('/api/v1/demo/incidents').status_code == 409


def test_deployment_bundle_excludes_secrets_and_media():
    root = Path(__file__).resolve().parents[1]
    ignore = (root / '.vercelignore').read_text().splitlines()
    assert {'.env', '.env.*', 'runtime', '/assets/', '/docs/', '*.mp4', '*.pptx', '.venv'} <= set(ignore)
    assert 'assets' not in ignore  # An unanchored rule would also hide web/assets.
    config = json.loads((root / 'vercel.json').read_text())
    assert config['framework'] == 'fastapi'
    assert 'backend/places.json' in config['functions']['app.py']['includeFiles']
