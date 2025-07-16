from backend.outils.fetchers import fetch_kpis
from backend.pymodels.kpis import DashboardStats
from fastapi import APIRouter

router = APIRouter()


@router.get("/get-kpis", response_model=DashboardStats)
async def get_kpis():
    return await fetch_kpis()
