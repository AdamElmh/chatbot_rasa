import httpx
from backend.pymodels.agents import AgentPage, Agent
from backend.pymodels.patrols import PatrolPage, Patrol
from backend.pymodels.checkpoints import CheckPointPage
from backend.pymodels.buildings import BuildingPage
from backend.pymodels.kpis import DashboardStats
from backend.pymodels.group_preferences import Preference, Group
from backend.pymodels.realtimeLocations import Location, RealTimeLocations
from typing import List, Union

MOCK_API_BASE = "https://51aa55af-b045-46dc-abec-b83ea66903ff.mock.pstmn.io"


# ----------------------------- AGENTS -----------------------------
async def fetch_active_agents() -> AgentPage:
    payload = {"enabled": True, "groupsUrns": None,
               "categoriesUrns": None, "query": None}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        data = res.json()
        return AgentPage.model_validate(data)


async def fetch_inactive_agents() -> AgentPage:
    payload = {"enabled": False, "groupsUrns": None,
               "categoriesUrns": None, "query": None}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        data = res.json()
        return AgentPage.model_validate(data)


async def fetch_agent(name: str = None, uid: str = None) -> Union[Agent, None]:
    # Fetch both active and inactive agents
    agent_pages = [await fetch_active_agents(), await fetch_inactive_agents()]
    # Combine all agents
    agents = []
    for page in agent_pages:
        agents.extend(getattr(page, "content", []))
    # Do case-insensitive, trimmed matching
    name = name.strip().lower() if name else None
    uid = uid.strip().lower() if uid else None

    for agent in agents:
        # Use attribute access (for Pydantic models)
        if name and getattr(agent, "fullName", "").strip().lower() == name:
            return agent
        if uid and getattr(agent, "uid", "").strip().lower() == uid:
            return agent
    return None


async def fetch_active_agents_fullname_to_urn():
    agents_data = await fetch_active_agents()  # This is an AgentPage model
    agents = getattr(agents_data, "content", [])
    mapping = {}
    for a in agents:
        # Use attribute access, not .get()
        full_name = (a.fullName or "").strip().lower()
        urn = a.urn
        if full_name and urn:
            mapping[full_name] = urn
    print("Agent name->urn mapping:", mapping)
    return mapping


# ---------------------------- Locations ------------------------

async def fetch_lastLocation(urn: str = None) -> Location:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/devices/lastLocation")
        res.raise_for_status()
        data = res.json()
        return Location.model_validate(data)


# Fetcher returns a list of realTimeLocation models
async def fetch_realTimeLocation():
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/devices/realTimeLocation")
        res.raise_for_status()
        data = res.json()
        flat_data = []
        for entry in data:
            flat_entry = entry.copy()
            location = flat_entry.pop("location", None)
            if location:
                # Move keys from location dict to top level
                flat_entry.update(location)
            flat_data.append(flat_entry)
        return [RealTimeLocations.model_validate(item) for item in flat_data]


async def get_agent_location(agent_full_name: str):
    agent_full_name = agent_full_name.strip().lower()
    name_to_urn = await fetch_active_agents_fullname_to_urn()
    agent_urn = name_to_urn.get(agent_full_name)
    if not agent_urn:
        return None

    data = await fetch_realTimeLocation()  # Should be a list!
    for entry in data:
        user = entry.user or {}
        urn = getattr(user, 'urn', None)
        if urn == agent_urn:
            loc = entry
            return {
                "agent": getattr(user, 'fullName',
                                 f"{getattr(user, 'firstName', '')} {getattr(user, 'lastName', '')}").title(),
                "latitude": loc.location.latitude,
                "longitude": loc.location.longitude,
                "time": loc.location.time,
                "battery": loc.location.metas.get("battery") if loc.location.metas else None,
                "signal": loc.location.metas.get("signalStrength") if loc.location.metas else None,
                "vehicle": entry.vehicle.dict() if entry.vehicle else {}
            }
    return None


# ---------------------------- PATROLS -------------------------------------------------------------

async def fetch_active_patrols() -> PatrolPage:
    payload = {}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/active/filter", json=payload)
        res.raise_for_status()
        data = res.json()

        return PatrolPage.model_validate(data)


async def fetch_inactive_patrols() -> PatrolPage:
    payload = {}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/canceled/filter", json=payload)
        data = res.json()

        return PatrolPage.model_validate(data)


# agents in a patrol (through agents assigned to a group attached to a patrol)
async def fetch_patrol_by_name(name: str) -> Union[Patrol, None]:
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/active/filter", json={})
        res.raise_for_status()
        data = res.json()
        for p in data.get("content", []):
            if p.get("name", "").lower() == name.lower():
                return p
        return None


async def fetch_agents_by_group_urns(group_urns: List[str]) -> List[dict]:
    payload = {"groupsUrns": group_urns, "enabled": None,
               "categoriesUrns": None, "query": None}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        return res.json().get("content", [])


async def agents_for_patrol(patrol_name: str) -> List[dict]:
    patrol = await fetch_patrol_by_name(patrol_name)
    if not patrol:
        return []

    group_urns = [g["urn"] for g in patrol.groupsUrns]
    if not group_urns:
        return []

    agents = await fetch_agents_by_group_urns(group_urns)
    # Return only what you need
    return [{"urn": a["urn"], "fullName": a["fullName"]} for a in agents]


async def fetch_active_checkpoints() -> CheckPointPage:
    payload = {"deleted": False, "message": False, "isPassenger": False,
               "groupsUrns": False, "startDate": False, "endDate": False}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/control-points/filter", json=payload)
        data = res.json()

        return CheckPointPage.model_validate(data)


async def fetch_inactive_checkpoints() -> CheckPointPage:
    payload = {"deleted": True, "message": False, "isPassenger": False,
               "groupsUrns": False, "startDate": False, "endDate": False}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/control-points/filter", json=payload)
        data = res.json()

        return CheckPointPage.model_validate(data)


async def fetch_buildings() -> BuildingPage:
    payload = {}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/buildings/filter", json=payload)
        data = res.json()

        return BuildingPage.model_validate(data)


async def fetch_kpis() -> DashboardStats:
    payload = {}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/kpis", json=payload)
        data = res.json()

        return DashboardStats.model_validate(data)


async def fetch_preferences() -> List[Preference]:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/preferences")
        data = res.json()

        return [Preference.model_validate(item) for item in data]


async def fetch_groups() -> List[Group]:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/groups/my")
        data = res.json()

        return [Group.model_validate(item) for item in data]
