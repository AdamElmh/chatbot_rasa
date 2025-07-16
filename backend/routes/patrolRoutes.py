from backend.pymodels.patrols import PatrolPage
from backend.outils.fetchers import fetch_active_patrols, fetch_inactive_patrols
from fastapi import APIRouter

router = APIRouter()


@router.get("/active-patrols", response_model=PatrolPage)
async def get_active_patrols():
    return await fetch_active_patrols()


@router.get("/inactive-patrol", response_model=PatrolPage)
async def get_inactive_patrols():
    return await fetch_inactive_patrols()
