from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine

# Routers
from app.routers import auth, agent, admin, audit, campaigns

app = FastAPI(title="Booth Data Analytics API")

# Create Tables
Base.metadata.create_all(bind=engine)

# CORS (Frontend React Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(agent.router)
app.include_router(admin.router)
app.include_router(audit.router)
app.include_router(campaigns.router)

@app.get("/")
def root():
    return {"message": "Booth Data Analytics Backend Running 🚀"}