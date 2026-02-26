from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AuditLogResponse(BaseModel):
    id: int
    user_id: int
    user_name: Optional[str]
    action_type: str
    details: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True