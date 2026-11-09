"""Ordinary QA is offline even when the developer shell has live credentials."""
import os
import pytest


@pytest.fixture(autouse=True)
def offline_public_service(request, monkeypatch):
    if request.module.__name__.split('.')[-1] in ('test_live_integration', 'test_live_open_meteo_integration'):
        return  # Its explicit opt-in gate owns the only permitted government network check.
    import urllib.request
    from backend.live import routes
    from backend.live.config import Settings
    from backend.live.providers import IMDAdapter
    from backend.live.service import LiveService
    def forbidden(*args, **kwargs):
        raise AssertionError('Network access forbidden in ordinary tests')
    monkeypatch.setattr(urllib.request.OpenerDirector, 'open', forbidden)
    for name in list(os.environ):
        if name.startswith(('AQUASIGHT_IMD_', 'AQUASIGHT_LIVE_', 'AQUASIGHT_OPEN_METEO_')) or name == 'AQUASIGHT_FORCE_PROVIDER_FAIL':
            monkeypatch.delenv(name)
    settings = Settings()
    monkeypatch.setattr(routes, 'service', LiveService(settings,
        [IMDAdapter(p, settings) for p in ('current_wx', 'stationnowcast')]))
