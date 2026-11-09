"""Stage-2 frozen acceptance tests: no claims of live warning or emergency operations."""
from fastapi.testclient import TestClient
from backend.app import app, sessions
import pytest

PAYLOAD = {
    'location': 'Powai', 'title': 'Simulated water at junction',
    'description': 'A fictional waterlogged junction for sandbox testing',
    'severity': 'High', 'category': 'Road waterlogging'
}

@pytest.fixture
def demo():
    with TestClient(app) as client:
        session = client.get('/api/v1/demo/session').json()
        def switch(role):
            nonlocal session
            response = client.post('/api/v1/demo/session/role',
                headers={'X-Demo-CSRF': session['csrf']}, json={'role': role})
            assert response.status_code == 200, response.text
            session = response.json()
        def write(url, body=None, **kwargs):
            return client.post(url, json=body if body is not None else {},
                               headers={'X-Demo-CSRF': session['csrf'], **kwargs.pop('headers', {})}, **kwargs)
        yield client, switch, write


def test_research_baseline_and_scope(demo):
    client, _, _ = demo
    health = client.get('/health').json()
    assert health['external_notifications_enabled'] is False
    result = client.get('/api/v1/research/assessment?date=2022-07-15').json()
    assert result['held_out'] and result['risk_class'] == 'High'
    assert result['flood_event_started'] is True
    assert abs(result['probability'] - .13068) < .00001
    assert 'city-level' in result['scope']
    evidence = client.get('/api/v1/research/evidence').json()
    assert evidence['test_events'] == 20 and evidence['model_version'] == '2.0.0-real'
    assert evidence['prauc'] > 0
    assert client.get('/api/v1/research/assessment?date=2026-11-01').status_code == 422


def test_public_neighborhood_status_never_implies_safety(demo):
    client, _, _ = demo
    for location in ('Powai', 'Kurla', 'Andheri'):
        data = client.get(f'/api/v1/public/neighborhoods/{location}').json()
        assert data['current_local_conditions'] == 'unavailable'
        assert data['verified_current_observations'] == []
        assert not data['official_alert_feed_connected']
        assert not data['research_predictions_included']
        assert not data['demo_records_included']
        assert 'does not mean safe' in data['explanation']
    assert client.get('/api/v1/public/neighborhoods/Unknown').status_code == 404
    assert len(client.get('/api/v1/map/wards').json()['features']) == 24


def test_signed_role_and_csrf_are_required(demo):
    client, switch, write = demo
    # A forged X-Demo-Role header no longer grants authority.
    response = write('/api/v1/demo/incidents', PAYLOAD, headers={'X-Demo-Role': 'citizen'})
    assert response.status_code == 403
    assert client.post('/api/v1/demo/session/role', json={'role': 'admin'}).status_code == 403
    assert client.post('/api/v1/demo/incidents', json=PAYLOAD).status_code == 403
    switch('citizen')
    created = write('/api/v1/demo/incidents', PAYLOAD)
    assert created.status_code == 200
    incident_id = created.json()['id']
    assert write(f'/api/v1/demo/incidents/{incident_id}/review', {'approved': True},
                 headers={'X-Demo-Role': 'admin'}).status_code == 403
    assert write('/api/v1/demo/reset', {}, headers={'X-Demo-Role': 'admin'}).status_code == 403
    assert write(f'/api/v1/demo/incidents/{incident_id}/progress', {'status': 'resolved'}).status_code == 403


def test_full_persisted_lifecycle_and_rejected_transitions(demo):
    client, switch, write = demo
    switch('citizen')
    created = write('/api/v1/demo/incidents', PAYLOAD)
    assert created.status_code == 200
    id = created.json()['id']
    endpoint = f'/api/v1/demo/incidents/{id}'
    assert write(endpoint + '/review', {'approved': True}).status_code == 403
    switch('dispatcher')
    assert write(endpoint + '/assign', {'team_id': 'TEAM-01'}).status_code == 422
    switch('verification')
    assert write(endpoint + '/review', {'approved': True}).json()['status'] == 'verified'
    assert write(endpoint + '/review', {'approved': True}).status_code == 422
    switch('dispatcher')
    assert write(endpoint + '/assign', {'team_id': 'TEAM-01'}).json()['status'] == 'assigned'
    assert write(endpoint + '/assign', {'team_id': 'TEAM-01'}).status_code == 422
    switch('field')
    assert write(endpoint + '/progress', {'status': 'resolved'}).status_code == 422
    for next_status in ('en_route', 'on_site', 'resolved'):
        assert write(endpoint + '/progress', {'status': next_status}).json()['status'] == next_status
    hist = client.get('/api/v1/demo/history', params={'incident_id': id}).json()['items']
    transitions = [(entry['from_status'], entry['to_status']) for entry in hist]
    assert ('pending', 'verified') in transitions
    assert ('verified', 'assigned') in transitions
    assert ('on_site', 'resolved') in transitions
    # Client/session retains its own persisted SQLite state across fresh API requests.
    assert next(i for i in client.get('/api/v1/demo/incidents').json()['items'] if i['id'] == id)['status'] == 'resolved'
    switch('admin')
    assert write('/api/v1/demo/reset').status_code == 200
    assert client.get('/api/v1/demo/analytics').json()['total'] == 3


def test_rejection_is_terminal(demo):
    client, switch, write = demo
    switch('verification')
    assert write('/api/v1/demo/incidents/AQ-1043/review', {'approved': False}).json()['status'] == 'rejected'
    assert write('/api/v1/demo/incidents/AQ-1043/review', {'approved': True}).status_code == 422
    switch('dispatcher')
    assert write('/api/v1/demo/incidents/AQ-1043/assign', {'team_id': 'TEAM-01'}).status_code == 422


def test_isolated_browsers_and_simulation_reset():
    with TestClient(app) as first, TestClient(app) as second:
        a = first.get('/api/v1/demo/session').json()
        b = second.get('/api/v1/demo/session').json()
        assert a['csrf'] != b['csrf']
        a = first.post('/api/v1/demo/session/role', json={'role':'citizen'},
                       headers={'X-Demo-CSRF': a['csrf']}).json()
        created = first.post('/api/v1/demo/incidents',json=PAYLOAD,headers={'X-Demo-CSRF':a['csrf']})
        assert created.status_code == 200
        id = created.json()['id']
        assert id in [i['id'] for i in first.get('/api/v1/demo/incidents').json()['items']]
        assert id not in [i['id'] for i in second.get('/api/v1/demo/incidents').json()['items']]
        a = first.post('/api/v1/demo/session/role',json={'role':'admin'},headers={'X-Demo-CSRF':a['csrf']}).json()
        assert first.post('/api/v1/demo/reset',headers={'X-Demo-CSRF':a['csrf']}).status_code == 200
        assert second.get('/api/v1/demo/analytics').json()['total'] == 3
        assert first.get('/api/v1/demo/analytics').json()['total'] == 3


def test_warning_approval_never_sends_real_notifications(demo):
    client, switch, write = demo
    switch('verification')
    warning = write('/api/v1/demo/incidents/AQ-1041/warnings').json()
    assert warning['status'] == 'draft'
    assert write('/api/v1/demo/warnings/' + warning['id'] + '/approve').status_code == 403
    switch('admin')
    assert write('/api/v1/demo/warnings/' + warning['id'] + '/approve').json()['status'] == 'approved_demo'
    assert client.get('/api/v1/demo/warnings').json()['delivery'] == 'sandbox only; no SMS, email, push, or WhatsApp'


def test_cookie_tampering_does_not_grant_permissions():
    with TestClient(app) as client:
        original = client.get('/api/v1/demo/session').json()
        raw = client.cookies.get(sessions.COOKIE)
        assert sessions.verify(raw)['role'] == 'observer'
        client.cookies.set(sessions.COOKIE, raw[:-1] + ('0' if raw[-1] != '0' else '1'))
        replacement = client.get('/api/v1/demo/session').json()
        assert replacement['role'] == 'observer'
        assert client.post('/api/v1/demo/reset', headers={'X-Demo-CSRF': original['csrf']}).status_code == 403
