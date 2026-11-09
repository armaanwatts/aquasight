"""Open-Meteo point-model precipitation; never an official observation or flood forecast."""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request
from zoneinfo import ZoneInfo
from .normalization import number, iso
from .transport import fetch_json, FeedError

LABEL = 'Model-based weather data (Open-Meteo). Not an official IMD observation.'
NOTICE = 'Rainfall information only. For warnings, follow official IMD / BMC / NDMA channels.'
ENDPOINT = 'https://api.open-meteo.com/v1/forecast'


def hour_boundary(at):
    return at.astimezone(ZoneInfo('Asia/Kolkata')).replace(minute=0, second=0, microsecond=0)


def request_url(place, at=None):
    # Absolute bounds also key upstream caches by hour. A cached relative request
    # can otherwise omit the last endpoint after the current hour advances.
    boundary = hour_boundary(at or datetime.now(timezone.utc))
    return ENDPOINT + '?' + urlencode({'latitude': place['lat'], 'longitude': place['lon'],
        'hourly': 'precipitation',
        'start_hour': (boundary-timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M'),
        'end_hour': (boundary+timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M'),
        'timezone': 'Asia/Kolkata', 'timeformat': 'unixtime', 'precipitation_unit': 'mm'})


def normalize(payload, place, fetched_at, requested_at=None):
    if not isinstance(payload, dict) or payload.get('error'):
        raise FeedError('invalid_response')
    try:
        if payload['hourly_units']['precipitation'] != 'mm' or payload['hourly_units']['time'] != 'unixtime':
            raise ValueError('units')
        if payload['utc_offset_seconds'] != 19800:
            raise ValueError('timezone')
        grid = {'latitude': number(payload['latitude'], -90, 90), 'longitude': number(payload['longitude'], -180, 180)}
        times, values = payload['hourly']['time'], payload['hourly']['precipitation']
        if not isinstance(times, list) or not isinstance(values, list) or len(times) != len(values) or not 48 <= len(times) <= 100:
            raise ValueError('series length')
        rows = {}
        for t, value in zip(times, values):
            at = datetime.fromtimestamp(number(t, 0, 4102444800), timezone.utc)
            if at in rows:
                raise ValueError('duplicate timestamp')
            rows[at] = number(value, 0, 3000)
        boundary = hour_boundary(requested_at or fetched_at).astimezone(timezone.utc)
        def window(start, end, count):
            points = [start + timedelta(hours=i) for i in range(1, count+1)]
            if points[-1] != end or any(t not in rows for t in points):
                raise ValueError('missing hourly coverage')
            return {'value': round(sum(rows[t] for t in points), 3), 'unit': 'mm',
                    'valid_from': iso(start), 'valid_until': iso(end),
                    'kind': 'model_past_estimate' if end <= boundary else 'model_weather_forecast'}
        totals = {key: window(boundary + timedelta(hours=a), boundary + timedelta(hours=b), b-a)
                  for key, a, b in [('last_3h', -3, 0), ('last_24h', -24, 0), ('next_6h', 0, 6), ('next_24h', 0, 24)]}
        series = [{'valid_from': iso(t-timedelta(hours=1)), 'valid_until': iso(t), 'value': v, 'unit': 'mm',
                   'kind': 'model_past_estimate' if t <= boundary else 'model_weather_forecast'}
                  for t, v in sorted(rows.items()) if boundary-timedelta(hours=24) < t <= boundary+timedelta(hours=24)]
        return {'provider': 'Open-Meteo', 'product': 'hourly_precipitation', 'source_name': LABEL,
                'type': 'model_based_weather', 'measurement_type': 'precipitation', 'place_id': place['id'],
                'observed_or_issued_at': iso(fetched_at), 'timestamp_meaning': 'retrieval time; model issue time not supplied',
                'model_issue_time': None, 'reference_time': iso(boundary), 'fetched_at': iso(fetched_at),
                'requested_point': {'latitude': place['lat'], 'longitude': place['lon']}, 'grid_point': grid,
                'totals': totals, 'hourly': series, 'provenance': request_url(place, requested_at or fetched_at),
                'attribution': 'Weather data by Open-Meteo.com (CC BY 4.0). AquaSight sums hourly precipitation.',
                'limitations': [LABEL, NOTICE, 'Point model value, not a station reading. Past values are model estimates. Model generation time is not supplied.']}
    except (KeyError, ValueError, TypeError, OverflowError):
        raise FeedError('invalid_response') from None


class OpenMeteoAdapter:
    provider = 'Open-Meteo'
    product = 'hourly_precipitation'
    coverage_mode = 'point'

    def __init__(self, place, settings, transport=None, clock=None):
        self.place = place
        self.place_id = place['id']
        self.key = 'open_meteo_' + place['id']
        self.enabled = settings.open_meteo and not settings.config_error
        self.max_age = settings.open_meteo_age
        self.poll_seconds = settings.open_meteo_ttl
        self.settings = settings
        self.transport = transport or (lambda url: fetch_json(Request(url, headers={'Accept': 'application/json'}), 5, 1))
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.failures = 0
        self.open_until = None

    def fetch(self):
        now = self.clock()
        if not self.enabled:
            raise FeedError('disabled')
        if self.settings.force_fail:
            raise FeedError('forced_failure')
        if self.open_until and now < self.open_until:
            raise FeedError('circuit_open')
        try:
            data = normalize(self.transport(request_url(self.place, now)), self.place, self.clock(), requested_at=now)
            self.failures, self.open_until = 0, None
            return [data], 0
        except Exception:
            self.failures += 1
            if self.failures >= self.settings.circuit_failures:
                self.open_until = now + timedelta(seconds=self.settings.circuit_seconds)
            raise
