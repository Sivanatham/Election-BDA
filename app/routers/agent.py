from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.house import House
from app.models.member import Member
from app.models.agent import User
from app.schemas.house import HouseCreate, HouseResponse
from app.schemas.agent import UpdatePassword, UserResponse
from app.core.dependencies import get_current_user

def require_agent(current_user: User = Depends(get_current_user)):
    if current_user.role != "agent":
        raise HTTPException(status_code=403, detail="Agent access required")
    return current_user
from passlib.context import CryptContext
from sqlalchemy import func

router = APIRouter(prefix="/agent", tags=["Agent Panel"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# agent profile

@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(require_agent)):
    return current_user

# //booth submit

@router.post("/booth", response_model=HouseResponse)
def submit_booth(
    data: HouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
):
    house = House(
        door_number=data.door_number
    )

    db.add(house)
    db.commit()
    db.refresh(house)

    for person in data.members:

        if person.age < 18:
            party = None
            feedback = None
        else:
            party = person.party
            feedback = person.feedback

        member = Member(
            name=person.name,
            age=person.age,
            gender=person.gender,
            party=party,
            feedback=feedback,
            house_id=house.id
        )

        db.add(member)

    db.commit()
    db.refresh(house)

    return house

#updated password
@router.patch("/password")
def update_password(
    data: UpdatePassword,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
):
    if not pwd_context.verify(data.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password incorrect")

    if pwd_context.verify(data.new_password, current_user.password):
        raise HTTPException(status_code=400, detail="New password must be different")

    current_user.password = pwd_context.hash(data.new_password)
    db.commit()

    return {"message": "Password updated successfully"}

# agent dashbord

@router.get("/dashboard")
def agent_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
):
    total_houses = db.query(House).filter(House.agent_id == current_user.id).count()
    total_members = db.query(Member).join(House).filter(House.agent_id == current_user.id).count()
    adults = db.query(Member).join(House).filter(House.agent_id == current_user.id, Member.age >= 18).count()
    minors = db.query(Member).join(House).filter(House.agent_id == current_user.id, Member.age < 18).count()

    return {
        "total_houses_collected": total_houses,
        "total_members_collected": total_members,
        "adult_members": adults,
        "minor_members": minors,
        "agent_region": current_user.region
    }