from pydantic import BaseModel, EmailStr
from typing import Optional
from app.models.agent import UserRole


# -----------------------------
# Base Schema (Common Fields)
# -----------------------------
class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    region: str
    role: UserRole


# -----------------------------
# Create User (Register)
# -----------------------------
class UserCreate(UserBase):
    password: str


# -----------------------------
# Response Schema
# -----------------------------
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None
    region: str
    role: UserRole

    class Config:
        from_attributes = True  

# -----------------------------
# Login Request

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# -----------------------------
# Update Password
# -----------------------------
class UpdatePassword(BaseModel):
    old_password: str
    new_password: str


# -----------------------------
# Optional: Update Profile
# -----------------------------
class UpdateProfile(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    region: Optional[str] = None