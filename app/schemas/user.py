from pydantic import BaseModel, EmailStr
from typing import Optional
from app.models.user import UserRole

# Existing user schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    class Config:
        orm_mode = True

# --- New schemas for auth ---
class LoginRequest(BaseModel):
    email: str
    password: str

class UpdatePassword(BaseModel):
    old_password: str
    new_password: str