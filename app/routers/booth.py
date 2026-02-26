from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.house import House
from app.models.member import Member
from app.schemas.booth import HouseCreate, HouseResponse
from app.core.dependencies import require_agent

router = APIRouter(prefix="/booth", tags=["Booth Survey"])


@router.post("/submit", response_model=HouseResponse)
def submit_house(
    data: HouseCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_agent)
):
    # Create house
    house = House(door_number=data.door_number)
    db.add(house)
    db.commit()
    db.refresh(house)

    for person in data.members:

        # Business rule: If age < 18 remove party & feedback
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