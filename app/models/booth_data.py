from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum
from datetime import datetime

class Gender(str, enum.Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    OTHER = "OTHER"

class Party(str, enum.Enum):
    PARTY_A = "PARTY A"
    PARTY_B = "PARTY B"
    PARTY_C = "PARTY C"
    PARTY_D = "PARTY D"
    OTHER = "OTHER"


class BoothData(Base):
    __tablename__ = "booth_data"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(Enum(Gender), nullable=False)
    Voter_ID = Column(String, unique=True, nullable=False)
    party = Column(Enum(Party), nullable=True)
    feedback = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    agent = relationship("User", back_populates="booth_data")