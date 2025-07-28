from backend.pymodels.patrols import PatrolPage
from backend.outils.fetchers import fetch_active_patrols, fetch_inactive_patrols, agents_for_patrol

from fastapi import APIRouter, HTTPException, Query

router = APIRouter()

# Fetch active/inactive agents and agents assigned to a patrols


@router.get("/active-patrols", response_model=PatrolPage)
async def get_active_patrols():
    return await fetch_active_patrols()


@router.get("/inactive-patrol", response_model=PatrolPage)
async def get_inactive_patrols():
    return await fetch_inactive_patrols()


@router.get("/agents-for-patrol", tags=["Patrols"])
async def get_agents_for_patrol(patrol_name: str = Query(..., description="Name of the patrol")):
    agents = await agents_for_patrol(patrol_name)
    if not agents:
        raise HTTPException(status_code=404, detail="Patrol or agents not found.")
    return {"patrol": patrol_name, "agents": agents}



