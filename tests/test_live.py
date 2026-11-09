"""Fixed provider fixtures only. Ordinary tests must never access government APIs."""
from datetime import datetime, timedelta, timezone
import json
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from backend.live.config import Settings, from_env
from backend.live.providers import IMDAdapter, normalize_imd
from backend.live.service import LiveService
from backend.live.normalization import nearest, stamp, active_warning
from backend.live.transport import FeedError, fetch_imd
from backend.live import routes
from backend.app import app

NOW = datetime(2026, 7, 1, 6, tzinfo=timezone.utc)
# Test-only coordinates/names are not an approved runtime station registry.
STATION = {'id': 'TEST', 'name': 'Test station', 'nowcast_name': 'TEST NOWCAST',
           'latitude': 19.1176, 'longitude': 72.9060,
           'provenance': 'https://api.imd.gov.in/public/api_reference.html'}
WX = {'Station Id': 'TEST', 'Station': 'Test station', 'Date of Observation': '2026-07-01',
      'Time of Observation': '05:30:00', 'Temperature': '28.5', 'Humidity': '85', 'Last 24 hrs Rainfall': '12.3'}
WARNING = {'Station': 'TEST NOWCAST', 'Date': '2026-07-01', 'toi': '1100', 'Vupto': '1400',
           'message': 'Test-only official-format warning text'}



def setup_service(transport=None, **overrides):
    settings = Settings(products=('current_wx', 'stationnowcast'), stations=[STATION], token='TEST-ONLY',
                        header='Authorization', permission=True, nowcast_timezone='Asia/Kolkata', **overrides)
    clock = [NOW]
    service = LiveService(settings, [IMDAdapter(p, settings, transport or (lambda p, _: [WX] if p == 'current_wx' else [WARNING]))
                                     for p in settings.products], lambda: clock[0])
    return service, clock


def test_documented_fields_and_units():
    records, rejected = normalize_imd([WX], 'current_wx', [STATION])
    assert not rejected and len(records) == 3
    assert [r['unit'] for r in records] == ['deg C', '%', 'mm']
    assert records[0]['value'] == 28.5
    assert records[0]['observed_or_issued_at'] == '2026-07-01T05:30:00+00:00'
    warnings, rejected = normalize_imd([WARNING], 'stationnowcast', [STATION], 'Asia/Kolkata')
    assert warnings[0]['valid_until'] == '2026-07-01T08:30:00+00:00'
    assert active_warning(warnings[0], NOW)
    assert not active_warning(warnings[0], NOW + timedelta(hours=3))
    assert not active_warning(warnings[0], NOW - timedelta(hours=1))


@pytest.mark.parametrize('field,value', [('Date of Observation', None), ('Time of Observation', ''),
    ('Time of Observation', '25:00'), ('Temperature', None), ('Temperature', '28 C'),
    ('Humidity', 'NaN'), ('Last 24 hrs Rainfall', '-999'), ('Last 24 hrs Rainfall', 'Trace')])
def test_partial_and_invalid_fields(field, value):
    records, rejected = normalize_imd([{**WX, field: value}], 'current_wx', [STATION])
    assert rejected
    assert all(r['unit'] in ('deg C', '%', 'mm') for r in records)
    if 'Observation' in field:
        assert not records


def test_timestamp_requires_timezone():
    with pytest.raises(ValueError):
        stamp('2026-07-01T05:30:00')


@pytest.mark.parametrize('update', [{'toi': ''}, {'Vupto': '1000'}, {'message': None}, {'Date': 'bad'}])
def test_invalid_warning_is_not_published(update):
    records, rejected = normalize_imd([{**WARNING, **update}], 'stationnowcast', [STATION], 'Asia/Kolkata')
    assert not records and rejected


def test_distance_limit_and_no_fallback():
    assert nearest('Powai', [STATION], 1)['distance_km'] == 0
    assert nearest('Andheri', [STATION], 1) is None
    service, _ = setup_service(maximum_km=1)
    local = service.project('Andheri')
    assert not local['verified_current_observations'] and not local['official_warnings']
    assert local['coverage']['status'] == 'local_data_unavailable'
    assert nearest('Powai', [], 10) is None


def test_disabled_credentials_and_configuration(monkeypatch):
    for key in list(__import__('os').environ):
        if key.startswith('AQUASIGHT_IMD_') or key.startswith('AQUASIGHT_LIVE_'):
            monkeypatch.delenv(key)
    settings = from_env()
    assert not settings.enabled('current_wx')
    def never(*args):
        pytest.fail('disabled provider fetched')
    service = LiveService(settings, [IMDAdapter('current_wx', settings, never)], lambda: NOW)
    data = service.project('Powai')
    assert data['providers'][0]['status'] == 'not_connected'
    assert data['source_checked_at'] is None
    monkeypatch.setenv('AQUASIGHT_LIVE_POLL_SECONDS', '1')
    assert from_env().config_error


def test_fresh_stale_partial_failure_and_last_success():
    calls = []
    def transport(product, _):
        calls.append(product)
        return [WX] if product == 'current_wx' else [WARNING]
    service, clock = setup_service(transport)
    fresh = service.project('Powai')
    assert fresh['current_local_conditions'] == 'current'
    assert len(fresh['official_warnings']) == 1
    service.project('Kurla')
    service.project()
    assert len(calls) == 2  # shared cache, not one fetch per citizen or neighborhood
    success = fresh['providers'][0]['last_success_at']
    def failed(*_):
        raise FeedError('upstream_error')
    for a in service.adapters:
        a.transport = failed
    clock[0] += timedelta(hours=4)
    failed_result = service.project('Powai')
    assert failed_result['current_local_conditions'] == 'feed_error'
    assert failed_result['verified_current_observations'][0]['freshness'] == 'stale'
    assert failed_result['providers'][0]['last_success_at'] == success
    assert failed_result['providers'][0]['fetch_at'] != success
    assert not failed_result['official_warnings']
    service, clock = setup_service()
    clock[0] += timedelta(hours=4)
    assert service.project('Powai')['current_local_conditions'] == 'stale'
    service, _ = setup_service(lambda p, _: [{**WX, 'Humidity': None}] if p == 'current_wx' else [WARNING])
    assert service.project('Powai')['current_local_conditions'] == 'partial'


def test_malformed_empty_future_and_unknown_station():
    with pytest.raises(ValueError):
        normalize_imd({'unexpected': WX}, 'current_wx', [STATION])
    assert normalize_imd([{**WX, 'Station Id': 'UNKNOWN'}], 'current_wx', [STATION]) == ([], 0)
    service, _ = setup_service(lambda p, _: [])
    assert service.project('Powai')['providers'][0]['error'] == 'no_usable_records'
    service, _ = setup_service(lambda p, _: [{**WX, 'Date of Observation': '2027-07-01'}] if p == 'current_wx' else [])
    assert service.project('Powai')['current_local_conditions'] == 'partial'


def test_public_endpoints_isolate_research_and_demo(monkeypatch):
    service, _ = setup_service()
    monkeypatch.setattr(routes, 'service', service)
    with TestClient(app) as client:
        for path in ('/api/v1/public/neighborhoods/Powai', '/api/v1/public/providers/health'):
            response = client.get(path)
            assert response.headers['cache-control'] == 'no-store'
            data = response.json()
            assert not data['demo_records_included'] and not data['research_predictions_included']
            serialized = json.dumps(data)
            for forbidden in ('AQ-104', 'risk_class', 'probability', 'TEST-ONLY', 'csrf'):
                assert forbidden not in serialized
        assert client.post('/api/v1/public/providers/health').status_code == 405


def test_single_refresh_under_concurrent_requests():
    calls = []
    service, _ = setup_service(lambda p, _: calls.append(p) or ([WX] if p == 'current_wx' else [WARNING]))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda _: service.project('Powai'), range(12)))
    assert len(calls) == 2


@pytest.mark.parametrize('code,expected', [(401, 'authentication_error'), (403, 'authentication_error'),
    (429, 'rate_limited'), (503, 'upstream_error')])
def test_transport_errors_no_retry_or_secret(monkeypatch, code, expected, caplog):
    from urllib.error import HTTPError
    import backend.live.transport as transport
    calls = []
    class Opener:
        def open(self, *a, **k):
            calls.append(1)
            raise HTTPError('https://api.imd.gov.in/', code, 'SECRET', {}, None)
    monkeypatch.setattr(transport, 'build_opener', lambda *_: Opener())
    service, _ = setup_service(fetch_imd)
    data = service.project('Powai')
    assert data['providers'][0]['error'] == expected
    assert len(calls) == 2  # once per product, no retry
    assert 'SECRET' not in caplog.text and 'TEST-ONLY' not in caplog.text


def test_bad_response_keeps_previous_success():
    service, clock = setup_service()
    first = service.project('Powai')
    service.adapters[0].transport = lambda *_: {'invalid': 'envelope'}
    clock[0] += timedelta(minutes=20)
    second = service.project('Powai')
    assert second['verified_current_observations'][0]['value'] == first['verified_current_observations'][0]['value']
    assert second['providers'][0]['last_success_at'] == first['providers'][0]['last_success_at']
    assert second['providers'][0]['error'] == 'invalid_response'


def test_registry_configuration_and_missing_station(monkeypatch, tmp_path):
    path = tmp_path / 'stations.json'
    path.write_text(json.dumps([STATION]))
    monkeypatch.setenv('AQUASIGHT_IMD_STATIONS_FILE', str(path))
    assert from_env().stations[0]['id'] == 'TEST'
    path.write_text(json.dumps([{**STATION, 'provenance': 'https://example.org/'}]))
    assert from_env().config_error
    service, _ = setup_service()
    service.settings.stations.append({**STATION, 'id': 'MISSING', 'latitude': 19.2})
    assert service.project('Powai')['current_local_conditions'] == 'partial'


def test_transport_timeout_retry_and_invalid_json(monkeypatch):
    import backend.live.transport as transport
    calls = []
    class Opener:
        def open(self, *_a, **_kw):
            calls.append(1)
            raise TimeoutError('sensitive exception')
    monkeypatch.setattr(transport, 'build_opener', lambda *_: Opener())
    monkeypatch.setattr(transport.time, 'sleep', lambda _: None)
    with pytest.raises(FeedError, match='upstream_error'):
        fetch_imd('current_wx', Settings(token='TEST', header='Authorization'))
    assert len(calls) == 2
    class Response:
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def read(self, _): return b'not json'
    class BadJSON:
        def open(self, *_a, **_kw): return Response()
    monkeypatch.setattr(transport, 'build_opener', lambda *_: BadJSON())
    with pytest.raises(FeedError, match='invalid_response'):
        fetch_imd('current_wx', Settings(token='TEST', header='Authorization'))
