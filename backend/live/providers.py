"""IMD documented field parsers. Units come from IMD current_wx field reference.
No live sample responses or fabricated runtime defaults. BMC is intentionally absent.
"""
from datetime import datetime
import re
from zoneinfo import ZoneInfo
from .normalization import iso, number

REFERENCE = 'https://api.imd.gov.in/public/api_reference.html'
BASE = 'https://api.imd.gov.in/api/v1/'


def normalize_imd(payload, product, stations, nowcast_timezone=''):
    if not isinstance(payload, list) or len(payload) > 10000:
        raise ValueError('unsupported provider envelope')
    records, rejected = [], 0
    for row in payload:
        try:
            if not isinstance(row, dict):
                raise ValueError('invalid row')
            key = 'Station Id' if product == 'current_wx' else 'Station'
            matches = [s for s in stations if str(row.get(key, '')) == s['id' if product == 'current_wx' else 'nowcast_name']]
            if not matches:
                continue  # Never reinterpret an unknown station as Mumbai coverage.
            s = matches[0]
            common = {'provider': 'IMD', 'product': product, 'source_name': 'India Meteorological Department',
                      'station': s, 'provenance': REFERENCE, 'station_provenance': s['provenance'],
                      'limitations': ['Station coverage only; no AquaSight flood forecast.'],
                      'valid_from': None, 'valid_until': None}
            if product == 'current_wx':
                # Published reference explicitly says UTC; accept only explicit date + clock.
                clock = str(row['Time of Observation'])
                if not re.fullmatch(r'\d{2}:\d{2}(:\d{2})?', clock):
                    raise ValueError('unsupported observation clock')
                fmt = '%Y-%m-%d %H:%M:%S' if len(clock) == 8 else '%Y-%m-%d %H:%M'
                at = datetime.strptime(str(row['Date of Observation']) + ' ' + clock, fmt).replace(tzinfo=ZoneInfo('UTC'))
                fields = [('Temperature', 'temperature', 'deg C', -90, 65),
                          ('Humidity', 'relative_humidity', '%', 0, 100),
                          ('Last 24 hrs Rainfall', 'rainfall_previous_24h', 'mm', 0, 3000)]
                for field, kind, unit, low, high in fields:
                    try:
                        value = number(row.get(field), low, high)
                        records.append({**common, 'type': 'observation', 'measurement_type': kind,
                                        'value': value, 'unit': unit, 'observed_or_issued_at': iso(at)})
                    except (ValueError, TypeError):
                        rejected += 1
            elif product == 'stationnowcast':
                # Reference gives HHmm but does not state timezone. Require provider confirmation.
                tz = ZoneInfo(nowcast_timezone)
                day = str(row['Date'])
                if not all(re.fullmatch(r'\d{4}', str(row[k])) for k in ('toi', 'Vupto')):
                    raise ValueError('unsupported nowcast clock')
                issued = datetime.strptime(day + str(row['toi']), '%Y-%m-%d%H%M').replace(tzinfo=tz)
                end = datetime.strptime(day + str(row['Vupto']), '%Y-%m-%d%H%M').replace(tzinfo=tz)
                text = row['message']
                if not isinstance(text, str) or not text.strip() or len(text) > 20000 or end <= issued:
                    raise ValueError('ambiguous validity or missing warning text')
                records.append({**common, 'type': 'official_warning', 'measurement_type': 'official_nowcast',
                                'value': None, 'unit': None, 'text': text, 'issuing_authority': 'IMD',
                                'observed_or_issued_at': iso(issued), 'valid_from': iso(issued), 'valid_until': iso(end)})
            else:
                raise ValueError('unsupported product')
        except (ValueError, KeyError, TypeError):
            rejected += 1
    return records, rejected


class IMDAdapter:
    """Adapter contract: key, provider, product, enabled, max_age, fetch() -> (records, rejected)."""
    provider = 'IMD'

    def __init__(self, product, settings, transport=None):
        from .transport import fetch_imd
        self.product = product
        self.key = 'imd_' + product
        self.enabled = settings.enabled(product)
        self.max_age = settings.observation_age if product == 'current_wx' else settings.warning_age
        self.settings = settings
        self.transport = transport or fetch_imd

    def fetch(self):
        return normalize_imd(self.transport(self.product, self.settings), self.product,
                             self.settings.stations, self.settings.nowcast_timezone)
