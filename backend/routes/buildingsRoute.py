from fastapi import APIRouter
from backend.pymodels.buildings import BuildingPage
from backend.outils.fetchers import fetch_buildings

router = APIRouter()


@router.get("/get-buildings", response_model=BuildingPage)
async def get_buildings():
    return await fetch_buildings()
