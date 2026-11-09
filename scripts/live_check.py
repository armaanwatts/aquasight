#!/usr/bin/env python3
"""Explicit real-network proof. No mocks. Exit nonzero if any place is unavailable."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.live import create_service
from backend.places import PLACE_LIST


def check(service, raw_dir=None):
    failed = False
    for place in PLACE_LIST:
        result = service.project(place['id'])
        weather = result['weather']
        if raw_dir:
            raw_dir.mkdir(parents=True, exist_ok=True)
            (raw_dir / (place['id'].replace(' ', '_') + '.json')).write_text(json.dumps(result, indent=2))
        print(json.dumps({'place': place['id'], 'checked_at': datetime.now(timezone.utc).isoformat(),
                         'weather': weather}, ensure_ascii=False), flush=True)
        failed |= not weather or weather['status'] != 'current'
    return failed


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repeat-after', type=int, default=0, help='Wait at least 901 seconds and recheck the SAME process cache')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.repeat_after and args.repeat_after < 901:
        parser.error('repeat-after must be >=901 seconds')
    service = create_service()
    failed = check(service, args.output)
    if args.repeat_after:
        import time
        time.sleep(args.repeat_after)
        failed |= check(service, args.output / 'second' if args.output else None)
    sys.exit(int(failed))
