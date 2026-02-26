from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HouseBase(BaseModel):
    door_number: str


class HouseCreate(HouseBase):
    pass


class HouseResponse(HouseBase):
    id: int
    created_at: datetime
    agent_id: Optional[int]

    class Config:
        from_attributes = True