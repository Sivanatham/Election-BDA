from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class Member(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)

    party = Column(String, nullable=True)
    feedback = Column(String, nullable=True)

    house_id = Column(Integer, ForeignKey("houses.id"), nullable=False)

    house = relationship("House", back_populates="members")