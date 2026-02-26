from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime


class House(Base):
    __tablename__ = "houses"

    id = Column(Integer, primary_key=True, index=True)

    door_number = Column(String, nullable=False)

    agent_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    members = relationship(
        "Member",
        back_populates="house",
        cascade="all, delete"
    )

    agent = relationship("User", back_populates="houses")