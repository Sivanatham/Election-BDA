from sqlalchemy.orm import Session
from app.schemas.user import UserCreate
from app.models.user import User, UserRole


# get user and emailID 

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

# get agent by ID
def get_agent_by_id(db: Session, agent_id: int):
    return db.query(User).filter(User.id == agent_id, User.role == UserRole.AGENT).first()

# create agent
def create_agent(db: Session, user: UserCreate):
    db_user = User(
        name=user.name,
        email=user.email,
        phone=user.phone,
        region=user.region,
        role=UserRole.AGENT,
        password=user.password  # password must already be hashed
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user

#get all agents list
def get_all_agents(db: Session):
    return db.query(User).filter(User.role == UserRole.AGENT).all()

#delete agent by admin
def delete_agent(db: Session, agent_id: int):
    agent = get_agent_by_id(db, agent_id)

    if not agent:
        return None

    db.delete(agent)
    db.commit()

    return agent
