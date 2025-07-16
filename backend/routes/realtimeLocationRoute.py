from fastapi import APIRouter
from backend.pymodels.realtimeLocations import RealTimeLocation
from backend.outils.fetchers import fetch_realTimeLocation

router = APIRouter()


@router.get("/get-realtimeLocation", response_model=RealTimeLocation)
async def get_realtimeLocation():
    return await fetch_realTimeLocation()
