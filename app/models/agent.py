from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


# Only 2 Roles Now
class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    AGENT = "AGENT"
    

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    region = Column(String, nullable=False)   
    password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.AGENT)
    booth_data = relationship("BoothData", back_populates="agent" , cascade="all, delete")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete")
    houses = relationship("House", back_populates="agent", cascade="all, delete")