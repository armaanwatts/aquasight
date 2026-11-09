"""Provider-neutral cache and public projection; no research or demo data dependencies.
Single-process cache, serialized refresh, on-demand polling; no background government traffic.
"""
from copy import deepcopy
from datetime import datetime, timezone
import logging
import json
from threading import Lock
from .normalization import PLACES, LIMITATION, active_warning, iso, nearest, quality
from .transport import FeedError

log = logging.getLogger('aquasight.live')


class LiveService:
    def __init__(self, settings, adapters, clock=None):
        self.settings, self.adapters = settings, adapters
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.lock = Lock()
        self.cache = {a.key: {'records': [], 'last_success_at': None, 'fetch_at': None,
                              'error': None, 'partial': False, 'next_poll': None} for a in adapters}

    def snapshot(self, place=None, refresh=True):
        with self.lock:
            now = self.clock()
            for adapter in self.adapters:
                if not refresh:
                    continue
                entry = self.cache[adapter.key]
                if place and getattr(adapter, 'place_id', place) != place:
                    continue
                if not adapter.enabled or (entry['next_poll'] and now < entry['next_poll']):
                    continue
                from datetime import timedelta
                entry['fetch_at'] = iso(now)
                entry['next_poll'] = now + timedelta(seconds=getattr(adapter, 'poll_seconds', self.settings.poll))
                try:
                    records, rejected = adapter.fetch()
                    if not records:
                        raise FeedError('no_usable_records')
                    covered = {r['station']['id'] for r in records if 'station' in r}
                    incomplete = bool(rejected) or (getattr(adapter, 'coverage_mode', '') != 'point' and any(s['id'] not in covered for s in self.settings.stations))
                    entry.update(records=records, last_success_at=iso(self.clock()), error=None, partial=incomplete)
                    log.info(json.dumps({'event': 'live_fetch', 'provider': adapter.provider, 'product': adapter.product,
                                         'outcome': 'partial' if incomplete else 'success', 'record_count': len(records)}))
                except Exception as exc:
                    # Never log upstream text, payloads, exception repr, request headers or URLs.
                    code = str(exc) if isinstance(exc, FeedError) and str(exc) in {
                        'authentication_error', 'rate_limited', 'upstream_error', 'invalid_response', 'no_usable_records', 'circuit_open', 'forced_failure', 'disabled'} else 'invalid_response'
                    entry['error'] = code
                    log.warning(json.dumps({'event': 'live_fetch', 'provider': adapter.provider, 'product': adapter.product, 'outcome': code}))
            return self.clock(), deepcopy(self.cache)

    def project(self, place=None, refresh=True):
        now, cache = self.snapshot(place, refresh=refresh)
        feeds, observations, warnings, weather = [], [], [], None
        for adapter in self.adapters:
            if place and getattr(adapter, 'place_id', place) != place:
                continue
            entry = cache[adapter.key]
            records = entry.pop('records')
            entry.pop('next_poll')
            states = [quality(r, now, adapter.max_age) for r in records]
            status = ('not_connected' if not adapter.enabled else 'feed_error' if entry['error'] else
                      'unavailable' if not states else 'stale' if all(s == 'stale' for s in states) else
                      'partial' if entry['partial'] or any(s != 'current' for s in states) else 'current')
            feeds.append({'provider': adapter.provider, 'product': adapter.product, 'status': status,
                          'configured': adapter.enabled, 'place_id': getattr(adapter, 'place_id', None), **entry,
                          'max_age_seconds': adapter.max_age, 'poll_seconds': getattr(adapter, 'poll_seconds', self.settings.poll)})
            if place is None:
                continue
            if getattr(adapter, 'coverage_mode', '') == 'point':
                # Failed/stale/partial model data is never returned as usable live rainfall.
                if status == 'current' and records:
                    weather = {**records[0], 'status': 'current', 'age_seconds': max(0, int((now - datetime.fromisoformat(records[0]['fetched_at'])).total_seconds())),
                               'fetch_at': entry['fetch_at'], 'last_success_at': entry['last_success_at'], 'max_age_seconds': adapter.max_age}
                else:
                    weather = {'provider': adapter.provider, 'status': 'unavailable', 'reason': entry['error'] or status,
                               'fetched_at': None, 'last_success_at': entry['last_success_at']}
                continue
            # Select nearest documented station for this feed, not the freshest/farthest value.
            station = nearest(place, self.settings.stations, self.settings.maximum_km)
            if station is None:
                continue
            for record in records:
                if record['station']['id'] != station['id']:
                    continue
                freshness = quality(record, now, adapter.max_age)
                value = {**record, 'station': station, 'freshness': freshness, 'source_status': status,
                         'fetch_at': entry['fetch_at'], 'last_success_at': entry['last_success_at'],
                         'limitations': record['limitations'] + [LIMITATION]}
                if record['type'] == 'official_warning':
                    if active_warning(record, now) and freshness != 'partial':
                        warnings.append(value)
                else:
                    observations.append(value)
        feeds.append({'provider': 'BMC', 'product': 'disaster_management', 'status': 'not_connected',
                      'configured': False, 'fetch_at': None, 'last_success_at': None,
                      'error': None, 'limitations': 'No verified authorized machine-readable endpoint or terms.'})
        common = {'providers': feeds, 'generated_at': iso(now), 'display_timezone': 'Asia/Kolkata',
                  'configuration_error': self.settings.config_error,
                  'explanation': 'Unavailable, stale, partial or failed data does not mean safe. Observations are not a flood forecast.',
                  'demo_records_included': False, 'research_predictions_included': False}
        if place is None:
            return common
        local_status = ('feed_error' if not observations and any(f.get('configured') and f.get('error') for f in feeds) else
                        'unavailable' if not observations else 'feed_error' if any(r['source_status'] == 'feed_error' for r in observations) else
                        'stale' if all(r['freshness'] == 'stale' for r in observations) else
                        'partial' if any(r['source_status'] == 'partial' or r['freshness'] != 'current' for r in observations) else 'current')
        return {**common, 'location': place, 'current_local_conditions': local_status,
                'verified_current_observations': observations, 'official_warnings': warnings, 'weather': weather,
                'official_alert_feed_connected': any(f['configured'] and f['product'] == 'stationnowcast' and f['last_success_at'] for f in feeds),
                'source_checked_at': max((f['fetch_at'] for f in feeds if f['fetch_at']), default=None),
                'coverage': {'maximum_station_distance_km': self.settings.maximum_km,
                             'rule': 'Nearest documented station by great-circle distance from approximate pilot place center.',
                             'limitations': LIMITATION,
                             'status': 'station_available' if observations else 'local_data_unavailable'}}
