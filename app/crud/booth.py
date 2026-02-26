from sqlalchemy.orm import Session
from app.models.house import House
from app.models.member import Member
from app.schemas.booth import HouseCreate

# Create House + Members
def create_house(db: Session, data: HouseCreate, agent_id: int):

    house = House(
        door_number=data.door_number,
        agent_id=agent_id
    )

    db.add(house)
    db.commit()
    db.refresh(house)

    for person in data.members:

        # Business Rule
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

# get all houses by admin
def get_all_houses(db: Session):
    return db.query(House).all()

# get house by agent
def get_houses_by_agent(db: Session, agent_id: int):
    return db.query(House).filter(House.agent_id == agent_id).all()

#get single house
def get_house(db: Session, house_id: int):
    return db.query(House).filter(House.id == house_id).first()

