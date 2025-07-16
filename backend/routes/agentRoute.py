from backend.pymodels.agents import AgentPage
from backend.outils.fetchers import fetch_active_agents, fetch_inactive_agents
from fastapi import APIRouter

router = APIRouter()


@router.get("/active-agents", response_model=AgentPage)
async def get_active_agents():
    return await fetch_active_agents()

@router.get("/inactive-agents", response_model=  AgentPage)
async def get_inactive_agents():
    return await fetch_inactive_agents()
