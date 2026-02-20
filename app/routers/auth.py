from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, LoginRequest
from app.models.user import User, UserRole
from app.crud.user import get_user_by_email, create_user  # ✅ Correct import
from passlib.context import CryptContext
from jose import jwt
import os
from dotenv import load_dotenv
from app.core.dependencies import require_manager
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
router = APIRouter(prefix="/auth", tags=["auth"])

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


from app.models.user import UserRole

@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Convert string role to enum
    try:
        user_role = UserRole(user.role.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of {[r.value for r in UserRole]}")
    
    user.password = hash_password(user.password)
    db_user = User(
        name=user.name,
        email=user.email,
        password=user.password,
        phone=user.phone,
        role=user_role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Login
@router.post("/login")
def login(user: LoginRequest, db: Session = Depends(get_db)):
    db_user = get_user_by_email(db, user.email)
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # ✅ Convert user id to string for JWT
    token_data = {"sub": str(db_user.id)}
    token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "access_token": token,
        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email,
            "role": db_user.role
        }
    }
