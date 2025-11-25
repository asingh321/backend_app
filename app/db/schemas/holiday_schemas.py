from pydantic import BaseModel, ConfigDict, field_serializer
from datetime import date as Date
from typing import Optional


class HolidayCreate(BaseModel):
    title: str
    date: Date    # <-- Use Date, not string
    reason: Optional[str] = None
    location_id: int

    model_config = ConfigDict(from_attributes=True)


class HolidayUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[Date] = None
    reason: Optional[str] = None
    location_id: Optional[int] = None
    is_active: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class HolidayResponse(BaseModel):
    id: int
    title: str
    date: Date   # <-- Keep as Date. Serializer converts it
    reason: Optional[str]
    location_id: int
    is_active: bool

    # 🚀 AUTO-CONVERT date → "YYYY-MM-DD"
    @field_serializer("date")
    def serialize_date(self, value: Date, _info):
        return value.isoformat()

    model_config = ConfigDict(from_attributes=True)
