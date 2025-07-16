import httpx
from backend.pymodels.agents import AgentPage
from backend.pymodels.patrols import PatrolPage
from backend.pymodels.checkpoints import CheckPointPage
from backend.pymodels.buildings import BuildingPage
from backend.pymodels.kpis import DashboardStats
from backend.pymodels.group_preferences import Preference, Group
from backend.pymodels.realtimeLocations import RealTimeLocation
from typing import List


MOCK_API_BASE = "https://51aa55af-b045-46dc-abec-b83ea66903ff.mock.pstmn.io"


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

    async  with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        data = res.json()

        return AgentPage.model_validate(data)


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


async def fetch_realTimeLocation() -> RealTimeLocation:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/devices/realtime-locations")
        data = res.json()

        return RealTimeLocation.model_validate(data)