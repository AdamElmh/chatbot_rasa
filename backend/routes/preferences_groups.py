from backend.pymodels.group_preferences import Group, Preference
from backend.outils.fetchers import fetch_groups, fetch_preferences
from fastapi import APIRouter
from typing import List

router = APIRouter()


@router.get("/get-preferences", response_model=List[Preference])
async def get_preferences():
    return await fetch_preferences()


@router.get("/get-groups", response_model=List[Group])
async def get_groups():
    return await fetch_groups()
