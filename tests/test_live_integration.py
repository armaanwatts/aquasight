"""Explicit authorized-access smoke check. Not part of ordinary offline QA."""
import os
import pytest


@pytest.mark.skipif(os.getenv('AQUASIGHT_RUN_LIVE_INTEGRATION') != '1', reason='Requires explicit authorized live access opt-in')
def test_authorized_provider_connection():
    from backend.live import create_service
    service = create_service()
    configured = [a for a in service.adapters if a.enabled]
    assert configured, 'No authorized provider configured'
    data = service.project()
    statuses = [f['status'] for f in data['providers'] if f['configured']]
    assert statuses and all(s in ('current', 'partial', 'stale') for s in statuses), 'Authorized provider check failed; inspect sanitized provider health'
