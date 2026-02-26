import app.models
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, Base, engine
from app.models.agent import User, UserRole
from passlib.context import CryptContext


Base.metadata.drop_all(bind=engine)  
# Create all tables (if not already)
Base.metadata.create_all(bind=engine)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

# Open DB session
db: Session = SessionLocal()

# Check if test admin exists
existing = db.query(User).filter(User.email == "admin@test.com").first()

if not existing:
    admin = User(   # ✅ Use same variable name everywhere
        name="Admin",
        email="admin@test.com",  # ✅ make email consistent (lowercase)
        password=hash_password("Admin123"),
        phone="1234567890",
        region="Head Office",
        role=UserRole.ADMIN
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    print("✅ Test admin created:", admin.id, admin.email)
else:
    print("ℹ️ Test admin already exists:", existing.id, existing.email)

# Close session
db.close()