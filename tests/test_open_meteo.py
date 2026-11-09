"""Model weather fixtures stay in tests. No government or weather API network requests."""
from datetime import datetime, timedelta, timezone
import json
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from backend.places import PLACE_LIST
from backend.live.config import Settings, from_env
from backend.live.open_meteo import OpenMeteoAdapter, normalize, LABEL
from backend.live.service import LiveService
from backend.live.transport import FeedError
from backend.live import routes

NOW = datetime(2026, 7, 1, 6, 0, tzinfo=timezone.utc)
# In IST the hour ends at UTC :30. No future timestamp is called an observation.
BOUNDARY = NOW.replace(hour=5, minute=30)


def fixture():
    return {'latitude': 19.1, 'longitude': 72.9, 'utc_offset_seconds': 19800,
            'hourly_units': {'time': 'unixtime', 'precipitation': 'mm'},
            'hourly': {'time': [int((BOUNDARY + timedelta(hours=i)).timestamp()) for i in range(-24, 25)],
                       'precipitation': [1.0]*49}}


def service(**kwargs):
    clock = [NOW]
    settings = Settings(**kwargs)
    adapters = [OpenMeteoAdapter(p, settings, lambda _: fixture(), lambda: clock[0]) for p in PLACE_LIST]
    return LiveService(settings, adapters, lambda: clock[0]), clock


def test_normalization_and_intervals():
    r = normalize(fixture(), PLACE_LIST[0], NOW)
    assert [v['value'] for v in r['totals'].values()] == [3, 24, 6, 24]
    assert r['totals']['last_24h']['kind'] == 'model_past_estimate'
    assert r['totals']['next_24h']['kind'] == 'model_weather_forecast'
    assert r['totals']['next_24h']['valid_until'] == (BOUNDARY + timedelta(hours=24)).isoformat()
    assert len(r['hourly']) == 48 and r['model_issue_time'] is None
    assert r['source_name'] == LABEL
    assert r['requested_point']['latitude'] == PLACE_LIST[0]['lat']


@pytest.mark.parametrize('change', [lambda p: p.update(hourly={}),
    lambda p: p['hourly_units'].update(precipitation='inch'),
    lambda p: p['hourly']['precipitation'].__setitem__(0, None),
    lambda p: p['hourly']['time'].__setitem__(1, p['hourly']['time'][0]),
    lambda p: p.update(utc_offset_seconds=0)])
def test_malformed(change):
    payload = fixture()
    change(payload)
    with pytest.raises(FeedError): normalize(payload, PLACE_LIST[0], NOW)


def test_stale_and_failed_data_hidden():
    s, clock = service()
    assert s.project('Powai')['weather']['status'] == 'current'
    # Cache prevents a fetch; stale data cannot be returned if max age < TTL.
    s.adapters[0].max_age = 60
    clock[0] += timedelta(seconds=61)
    stale = s.project('Powai')['weather']
    assert stale['status'] == 'unavailable' and stale['reason'] == 'stale'
    assert 'totals' not in stale
    clock[0] += timedelta(minutes=20)
    s.adapters[0].transport = lambda _: (_ for _ in ()).throw(TimeoutError())
    result = s.project('Powai')['weather']
    assert result['status'] == 'unavailable' and 'totals' not in result
    assert result['last_success_at'] is not None


def test_disabled_and_forced_failure(monkeypatch):
    for kwargs, reason in [({'open_meteo': False}, 'not_connected'), ({'force_fail': True}, 'forced_failure')]:
        s, _ = service(**kwargs)
        result = s.project('Powai')['weather']
        assert result['status'] == 'unavailable' and result['reason'] == reason
        assert 'totals' not in result
    monkeypatch.setenv('AQUASIGHT_LIVE_OPEN_METEO', 'false')
    assert not from_env().open_meteo
    monkeypatch.setenv('AQUASIGHT_FORCE_PROVIDER_FAIL', '1')
    assert from_env().force_fail


def test_circuit_breaker_and_recovery():
    s, clock = service(circuit_failures=1, circuit_seconds=900)
    adapter = s.adapters[0]
    calls = []
    def bad(_):
        calls.append(1)
        raise TimeoutError()
    adapter.transport = bad
    with pytest.raises(TimeoutError): adapter.fetch()
    with pytest.raises(FeedError, match='circuit_open'): adapter.fetch()
    assert len(calls) == 1
    clock[0] += timedelta(seconds=901)
    adapter.transport = lambda _: fixture()
    assert adapter.fetch()[0] and adapter.failures == 0


def test_all_places_and_public_isolation(monkeypatch):
    s, _ = service()
    monkeypatch.setattr(routes, 'service', s)
    with TestClient(app) as client:
        places = client.get('/api/v1/public/places').json()['places']
        assert len(places) == 10
        for p in places:
            result = client.get('/api/v1/public/neighborhoods/' + p['id']).json()
            assert result['weather']['place_id'] == p['id']
            assert result['weather']['status'] == 'current'
            assert not result['verified_current_observations']
            assert not result['research_predictions_included'] and not result['demo_records_included']
            for forbidden in ('probability', 'risk_class', 'AQ-104', 'csrf'):
                assert forbidden not in json.dumps(result)
        assert client.get('/api/v1/public/neighborhoods/Unknown').status_code == 404


def test_transport_timeout_once_then_retry(monkeypatch):
    import backend.live.transport as transport
    class Reply:
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def read(self, _): return json.dumps(fixture()).encode()
    calls = []
    class Opener:
        def open(self, request, timeout):
            assert timeout == 5
            calls.append(1)
            if len(calls) == 1: raise TimeoutError()
            return Reply()
    monkeypatch.setattr(transport, 'build_opener', lambda *_: Opener())
    monkeypatch.setattr(transport.time, 'sleep', lambda _: None)
    adapter = OpenMeteoAdapter(PLACE_LIST[0], Settings(), clock=lambda: NOW)
    assert adapter.fetch()[0] and len(calls) == 2


def test_request_cache_key_changes_at_local_hour_and_uses_absolute_bounds():
    from urllib.parse import urlparse, parse_qs
    from backend.live.open_meteo import request_url
    before = request_url(PLACE_LIST[0], NOW)
    after = request_url(PLACE_LIST[0], NOW + timedelta(hours=1))
    assert before != after
    query = parse_qs(urlparse(before).query)
    assert query['start_hour'] == ['2026-06-30T11:00']
    assert query['end_hour'] == ['2026-07-02T11:00']
    assert 'past_hours' not in query and 'forecast_hours' not in query


def test_fetch_crossing_hour_keeps_the_requested_validity_window():
    # Response remains valid for its requested intervals even if retrieval crosses an hour.
    settings = Settings()
    times = iter([NOW, NOW + timedelta(hours=1)])
    adapter = OpenMeteoAdapter(PLACE_LIST[0], settings, lambda _: fixture(), lambda: next(times))
    record = adapter.fetch()[0][0]
    assert record['reference_time'] == BOUNDARY.isoformat()
    assert record['fetched_at'] == (NOW + timedelta(hours=1)).isoformat()
    assert record['totals']['next_24h']['value'] == 24
