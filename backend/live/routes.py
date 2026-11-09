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
    return service.project(place)


@router.get('/providers/health')
def provider_health(response: Response):
    response.headers['Cache-Control'] = 'no-store'
    return service.project()


@router.get('/places')
def places():
    return {'places': PLACE_LIST}
