"""Opt-in actual network requests for every configured place; no replay fixtures."""
import os
import pytest


@pytest.mark.skipif(os.getenv('AQUASIGHT_RUN_LIVE_INTEGRATION') != '1', reason='Explicit real-weather network opt-in required')
def test_open_meteo_every_place():
    from backend.live import create_service
    from backend.places import PLACE_LIST
    s = create_service()
    for p in PLACE_LIST:
        w = s.project(p['id'])['weather']
        assert w and w['status'] == 'current', f"Unavailable: {p['id']}"
        assert w['source_name'] == 'Model-based weather data (Open-Meteo). Not an official IMD observation.'
        assert len(w['hourly']) == 48
