"""Environment-only credentials; fail closed on incomplete authorization/configuration."""
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo
from .normalization import number


@dataclass
class Settings:
    products: tuple = ()
    stations: list = field(default_factory=list)
    token: str = field(default='', repr=False)
    header: str = ''
    scheme: str = ''
    permission: bool = False
    poll: int = 900
    observation_age: int = 10800
    warning_age: int = 10800
    maximum_km: float = 10
    timeout: float = 5
    retries: int = 1
    nowcast_timezone: str = ''
    config_error: bool = False
    open_meteo: bool = True
    open_meteo_ttl: int = 900
    open_meteo_age: int = 5400
    circuit_failures: int = 3
    circuit_seconds: int = 1800
    force_fail: bool = False

    def enabled(self, product):
        return (not self.config_error and self.permission and bool(self.token) and bool(self.stations)
                and self.header.lower() in ('authorization', 'x-api-key') and product in self.products
                and (product != 'stationnowcast' or bool(self.nowcast_timezone)))


def from_env():
    try:
        def integer(name, default, minimum, maximum):
            value = int(os.getenv(name) or default)
            if not minimum <= value <= maximum:
                raise ValueError('configuration range')
            return value
        stations = []
        path = os.getenv('AQUASIGHT_IMD_STATIONS_FILE')
        if path:
            raw = json.loads(Path(path).read_text())
            if not isinstance(raw, list) or len(raw) > 500:
                raise ValueError('station registry')
            for s in raw:
                # Only explicitly reviewed official station coordinates may be configured.
                parsed = urlparse(s['provenance'])
                if parsed.scheme != 'https' or not (parsed.hostname or '').endswith('.imd.gov.in'):
                    raise ValueError('official station provenance required')
                stations.append({'id': str(s['id']), 'name': str(s['name']), 'nowcast_name': str(s.get('nowcast_name', '')),
                                 'latitude': number(s['latitude'], -90, 90), 'longitude': number(s['longitude'], -180, 180),
                                 'provenance': s['provenance']})
            if len({s['id'] for s in stations}) != len(stations) or any(not s['id'] or not s['name'] for s in stations):
                raise ValueError('invalid station registry')
        tz = os.getenv('AQUASIGHT_IMD_NOWCAST_TIMEZONE', '')
        if tz:
            ZoneInfo(tz)
        token = os.getenv('AQUASIGHT_IMD_TOKEN', '')
        scheme = os.getenv('AQUASIGHT_IMD_AUTH_SCHEME', '')
        if any(c in token + scheme for c in '\r\n'):
            raise ValueError('invalid credentials')
        products = tuple(filter(None, os.getenv('AQUASIGHT_IMD_PRODUCTS', '').split(',')))
        if 'stationnowcast' in products and (any(not s['nowcast_name'] for s in stations) or len({s['nowcast_name'] for s in stations}) != len(stations)):
            raise ValueError('unique nowcast mapping required')
        if any(p not in ('current_wx', 'stationnowcast') for p in products):
            raise ValueError('unsupported product')
        return Settings(open_meteo=os.getenv('AQUASIGHT_LIVE_OPEN_METEO', 'true').lower() != 'false',
            open_meteo_ttl=integer('AQUASIGHT_OPEN_METEO_TTL_SECONDS', 900, 900, 86400),
            open_meteo_age=integer('AQUASIGHT_OPEN_METEO_MAX_AGE_SECONDS', 5400, 60, 86400),
            circuit_failures=integer('AQUASIGHT_OPEN_METEO_CIRCUIT_FAILURES', 3, 1, 10),
            circuit_seconds=integer('AQUASIGHT_OPEN_METEO_CIRCUIT_SECONDS', 1800, 900, 86400),
            force_fail=os.getenv('AQUASIGHT_FORCE_PROVIDER_FAIL') == '1', products=products, stations=stations, token=token,
            header=os.getenv('AQUASIGHT_IMD_AUTH_HEADER', ''), scheme=scheme,
            permission=os.getenv('AQUASIGHT_IMD_ACCESS_APPROVED') == 'true',
            poll=integer('AQUASIGHT_LIVE_POLL_SECONDS', 900, 300, 86400),
            observation_age=integer('AQUASIGHT_LIVE_OBSERVATION_MAX_AGE_SECONDS', 10800, 60, 86400),
            warning_age=integer('AQUASIGHT_LIVE_WARNING_MAX_AGE_SECONDS', 10800, 60, 86400),
            maximum_km=number(os.getenv('AQUASIGHT_LIVE_MAX_STATION_KM') or 10, 0.1, 50),
            timeout=integer('AQUASIGHT_LIVE_TIMEOUT_SECONDS', 5, 1, 15),
            retries=integer('AQUASIGHT_LIVE_RETRIES', 1, 0, 1), nowcast_timezone=tz)
    except Exception:
        # Do not expose config values, paths, JSON or credentials in public responses/logs.
        return Settings(config_error=True, open_meteo=False)
