"""Authorized observation/warning integration; disabled without access configuration."""
from .config import from_env
from .providers import IMDAdapter
from .service import LiveService
from .open_meteo import OpenMeteoAdapter
from ..places import PLACE_LIST


def create_service():
    settings = from_env()
    return LiveService(settings, [IMDAdapter(p, settings) for p in ('current_wx', 'stationnowcast')] +
                       [OpenMeteoAdapter(p, settings) for p in PLACE_LIST])
