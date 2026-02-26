from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Member Create Schema
class MemberCreate(BaseModel):
    name: str = Field(..., example="Ramesh")
    age: int = Field(..., ge=0, example=45)
    gender: str = Field(..., example="Male")
    party: Optional[str] = Field(None, example="DMK")
    feedback: Optional[str] = Field(None, example="Strong supporter")

# Member Create Schema
class HouseCreate(BaseModel):
    door_number: str = Field(..., example="12A")
    members: List[MemberCreate]

# Member Response Schema
class MemberResponse(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    party: Optional[str]
    feedback: Optional[str]

    class Config:
        from_attributes = True   

# House Response Schema
class MemberResponse(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    party: Optional[str]
    feedback: Optional[str]

    class Config:
        from_attributes = True   # For Pydantic v2