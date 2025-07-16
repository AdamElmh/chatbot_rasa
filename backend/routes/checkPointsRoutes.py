from fastapi import APIRouter
from backend.outils.fetchers import fetch_active_checkpoints, fetch_inactive_checkpoints
from backend.pymodels.checkpoints import CheckPointPage

router = APIRouter()


@router.get("/active-checkpoints", response_model=CheckPointPage)
async def get_active_checkpoints():
    return await fetch_active_checkpoints()


@router.get("/inactive-checkpoints", response_model=CheckPointPage)
async def get_inactive_checkpoints():
    return await fetch_inactive_checkpoints()
