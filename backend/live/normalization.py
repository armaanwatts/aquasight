"""Provider-neutral quality, time and station coverage policy. No model or sandbox imports."""
from datetime import datetime, timezone
from math import asin, cos, radians, sin, sqrt, isfinite

UTC = timezone.utc
from ..places import PLACES
LIMITATION = 'Nearest station observation, not a neighborhood measurement or flood/safety assessment. Pilot place coordinates are approximate.'


def stamp(value):
    if not isinstance(value, str):
        raise ValueError('timestamp required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timezone required')
    return result.astimezone(UTC)


def iso(value):
    return value.astimezone(UTC).isoformat()


def number(value, low, high):
    if isinstance(value, bool) or value is None:
        raise ValueError('measurement missing')
    result = float(value)
    if not isfinite(result) or not low <= result <= high:
        raise ValueError('measurement outside supported range')
    return result


def distance(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    return 6371 * 2 * asin(min(1, sqrt(sin((lat2-lat1)/2)**2 + cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2)))


def nearest(place, stations, maximum):
    eligible = [(distance(PLACES[place], (s['latitude'], s['longitude'])), s) for s in stations]
    if not eligible:
        return None
    km, station = min(eligible, key=lambda x: (x[0], x[1]['id']))
    return {**station, 'distance_km': round(km, 2)} if km <= maximum else None


def quality(record, now, max_age):
    age = (now - stamp(record['observed_or_issued_at'])).total_seconds()
    if age < -300:
        return 'partial'
    if age > max_age:
        return 'stale'
    return 'current'


def active_warning(record, now):
    # No invented validity. Incomplete, future, and expired warnings are never active.
    try:
        start, end = stamp(record['valid_from']), stamp(record['valid_until'])
        issued = stamp(record['observed_or_issued_at'])
        return issued <= now and start <= now < end and start < end
    except (ValueError, KeyError, TypeError):
        return False
