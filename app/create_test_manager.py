from sqlalchemy.orm import Session
from app.db.database import SessionLocal, Base, engine
from app.models.user import User, UserRole
from passlib.context import CryptContext

# Create all tables (if not already)
Base.metadata.create_all(bind=engine)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(password: str):
    return pwd_context.hash(password)

# Open DB session
db: Session = SessionLocal()

# Check if test manager exists
existing = db.query(User).filter(User.email == "manager@test.com").first()

if not existing:
    manager = User(
        name="Test Manager",
        email="manager@test.com",
        password=hash_password("Manager123"),
        phone="1234567890",
        role=UserRole.MANAGER
    )
    db.add(manager)
    db.commit()
    db.refresh(manager)
    print("✅ Test manager created:", manager.id, manager.email)
else:
    print("ℹ️ Test manager already exists:", existing.id, existing.email)

# Close session
db.close()
