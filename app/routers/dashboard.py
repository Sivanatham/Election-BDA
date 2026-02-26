from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.database import get_db
from Backend.app.models.booth_data import Call
from Backend.app.models.agent import User
from app.core.dependencies import get_current_user, require_manager, require_chief

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # Only manager or chief
    if current_user.role not in ["manager", "chief"]:
        raise HTTPException(status_code=403, detail="Access denied")

    total_calls = db.query(Call).count()
    assigned_calls = db.query(Call).filter(Call.assigned_to_id.isnot(None)).count()
    unassigned_calls = total_calls - assigned_calls
    total_employees = db.query(User).filter(User.role == "employee").count()

    # Top performers (employees with most CONNECTED calls)
    top_performers = (
        db.query(User.name, func.count(Call.id).label("completed_calls"))
        .join(Call, Call.assigned_to_id == User.id)
        .filter(Call.status == "CONNECTED")
        .group_by(User.name)
        .order_by(func.count(Call.id).desc())
        .limit(5)
        .all()
    )

    # Call status distribution
    status_distribution = db.query(Call.status, func.count(Call.id)).group_by(Call.status).all()
    status_dict = {status.value: count for status, count in status_distribution}

    return {
        "total_calls": total_calls,
        "assigned_calls": assigned_calls,
        "unassigned_calls": unassigned_calls,
        "total_employees": total_employees,
        "top_performers": [{"name": name, "completed_calls": completed_calls} for name, completed_calls in top_performers],
        "status_distribution": status_dict
    }
