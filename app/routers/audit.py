from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.audit import AuditLog
from app.core.dependencies import get_current_user
from app.models.agent import UserRole
router = APIRouter(prefix="/audit", tags=["Audit"])
@router.get("/")
def get_my_audit_logs(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get audit logs of logged-in user (Admin or Agent)
    """

    logs = (
        db.query(AuditLog)
        .filter(AuditLog.user_id == current_user.id)
        .order_by(AuditLog.timestamp.desc())
        .all()
    )

    return [
        {
            "id": log.id,
            "action_type": log.action_type,
            "details": log.details,
            "timestamp": log.timestamp
        }
        for log in logs
    ]

@router.get("/all")
def get_all_audit_logs(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Admin can see all audit logs
    """

    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .all()
    )

    return logs