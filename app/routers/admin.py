from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.agent import User, UserRole
from app.schemas.agent import UpdatePassword, UserResponse
from app.core.dependencies import get_current_user

def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(prefix="/users", tags=["Users"])



# admin profile

@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

#updated password
@router.patch("/me/password")
def update_password(
    data: UpdatePassword,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify old password
    if not pwd_context.verify(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password incorrect")

    # Hash new password
    current_user.password = pwd_context.hash(data.new_password)

    db.commit()

    return {"message": "Password updated successfully"}

#agent list for admin
@router.get("/agents", response_model=list[UserResponse])
def get_agents(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    agents = db.query(User).filter(User.role == UserRole.AGENT).all()
    return agents

#delete agent by admin
@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Cannot delete admin")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}

    