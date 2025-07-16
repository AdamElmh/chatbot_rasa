from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class Location(BaseModel):
    urn: Optional[str] = ""
    latitude: Optional[int] = 0
    longitude: Optional[int] = 0
    elevation: Optional[int] = 0
    altitude: Optional[int] = 0
    accuracy: Optional[int] = 0
    time: Optional[datetime] = None
    metas: Optional[Dict[str, Any]] = {}
    subject: Optional[str] = ""
    source: Optional[str] = ""


class User(BaseModel):
    urn: Optional[str] = ""
    firstName: Optional[str] = ""
    lastName: Optional[str] = ""


class Profile(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


class Vehicle(BaseModel):
    licencePlate: Optional[str] = ""
    label: Optional[str] = ""
    rfid: Optional[str] = ""


class RealTimeLocation(BaseModel):
    location: Optional[Location] = None
    user: Optional[User] = None
    vehicle: Optional[Vehicle] = None
