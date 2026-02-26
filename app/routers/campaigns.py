from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.db.database import get_db
from app.models.campaign import Campaign
from app.core.dependencies import get_current_user

def require_admin(current_user=Depends(get_current_user)):
    from app.models.agent import UserRole
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


class CampaignCreate(BaseModel):
    name: str


@router.get("/", response_model=List[str])
def get_campaigns(db: Session = Depends(get_db)):
    campaigns = db.query(Campaign).all()
    return [c.name for c in campaigns]


@router.post("/")
def add_campaign(
    campaign: CampaignCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin)
):
    existing = db.query(Campaign).filter(Campaign.name == campaign.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Campaign already exists")

    new_campaign = Campaign(name=campaign.name)
    db.add(new_campaign)
    db.commit()

    return {"message": "Campaign added successfully"}