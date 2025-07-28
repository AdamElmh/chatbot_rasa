from backend.pymodels.agents import AgentPage, Agent
from backend.outils.fetchers import fetch_active_agents, fetch_inactive_agents, fetch_agent
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()


@router.get("/active-agents", response_model=AgentPage)
async def get_active_agents():
    return await fetch_active_agents()


@router.get("/inactive-agents", response_model=AgentPage)
async def get_inactive_agents():
    return await fetch_inactive_agents()


@router.get("/agent", response_model=Agent)
async def get_agent(
        name: str = Query(None, description="Full name of the agent"),
        uid: str = Query(None, description="UID of the agent")
):
    agent = await fetch_agent(name=name, uid=uid)
    if agent:
        return agent
    raise HTTPException(status_code=404, detail="Agent not found.")
