from pydantic import BaseModel
from typing import Optional
from datetime import date, time

class EmployeeScheduleBase(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    day_of_week: Optional[str] = None
    start_time: time
    end_time: time
    shift_type: Optional[str] = None
    is_recurring: Optional[bool] = False

class EmployeeScheduleCreate(EmployeeScheduleBase):
    employee_id: int   # required for create

class EmployeeScheduleUpdate(EmployeeScheduleBase):
    pass  # all fields optional for update

class EmployeeScheduleOut(EmployeeScheduleBase):
    id: int
    employee_id: int

    class Config:
        from_attributes = True
