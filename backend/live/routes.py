"""Read-only public routes; deliberately independent from SQLite and research."""
from fastapi import APIRouter, HTTPException, Response
from . import create_service
from .normalization import PLACES
from ..places import PLACE_LIST

router = APIRouter(prefix='/api/v1/public')
service = create_service()


@router.get('/neighborhoods/{place}')
def neighborhood(place: str, response: Response):
    if place not in PLACES:
        raise HTTPException(404, 'Unknown pilot neighborhood')
    response.headers['Cache-Control'] = 'no-store'
    result = service.project(place)
    # Share model-only responses on the hosting CDN; browser still checks actual fetched-at age.
    # Never cache configured official warnings here: their validity must be checked per response.
    if not any(a.enabled and getattr(a, 'coverage_mode', '') != 'point' for a in service.adapters):
        weather = result.get('weather') or {}
        ttl = min(900, max(0, weather.get('max_age_seconds', 0) - weather.get('age_seconds', 0) - 1)) if weather.get('status') == 'current' else 30
        response.headers['Vercel-CDN-Cache-Control'] = f'public, s-maxage={ttl}'
    return result


@router.get('/providers/health')
def provider_health(response: Response):
    response.headers['Cache-Control'] = 'no-store'
    return service.project(refresh=False)


@router.get('/places')
def places():
    return {'places': PLACE_LIST}
