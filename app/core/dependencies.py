from fastapi import Depends, HTTPException, status,Header,Security
from fastapi.security.api_key import APIKeyHeader
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.agent import User
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

# Custom header for Swagger Authorize
api_key_header = APIKeyHeader(name="token", auto_error=True)

def get_current_user(token: str = Security(api_key_header), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=401, detail="Could not validate credentials")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            print("DEBUG: JWT payload missing 'sub'")
            raise credentials_exception
    except JWTError as e:
        print("DEBUG: JWT decode error:", e)
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        print("DEBUG: No user found with id", user_id)
        raise credentials_exception
    return user


# Role-based access
def require_manager(current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Manager access required")
    return current_user

def require_employee(current_user: User = Depends(get_current_user)):
    if current_user.role != "employee":
        raise HTTPException(status_code=403, detail="Employee access required")
    return current_user

def require_chief(current_user: User = Depends(get_current_user)):
    if current_user.role != "chief":
        raise HTTPException(status_code=403, detail="Chief access required")
    return current_user