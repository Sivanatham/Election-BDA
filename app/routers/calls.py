from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import List,Dict
from app.db.database import get_db
from app.models.audit import AuditLog
from app.models.call import Call, CallStatus, Priority, Campaign
from app.schemas.call import CallCreate, CallResponse
from app.crud.call import get_all_calls, create_call, update_call_status, delete_call
from app.core.dependencies import require_manager, require_employee, get_current_user
import pandas as pd
from app.models.user import User
from sqlalchemy import func
from fastapi import Body
from datetime import datetime
# Dynamic campaigns storage (manager-added)
dynamic_campaigns: List[str] = []

router = APIRouter(prefix="/calls", tags=["calls"])

# -------------------------
# Audit helper
# -------------------------
def log_manager_action(db: Session, manager_id: int, action_type: str, details: str = None):
    audit = AuditLog(manager_id=manager_id, action_type=action_type, details=details)
    db.add(audit)
    db.commit()

# -------------------------
# Manager: get all calls
# -------------------------
from fastapi import Query

@router.get("/", response_model=List[CallResponse])
def read_calls(
    db: Session = Depends(get_db),
    current_user=Depends(require_manager),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    customer_name: str = Query(None, description="Filter by customer name"),
    phone: str = Query(None, description="Filter by phone number"),
    status: str = Query(None, description="Filter by call status"),
    priority: str = Query(None, description="Filter by priority"),
    campaign: str = Query(None, description="Filter by campaign"),
):
    query = db.query(Call)

    if customer_name:
        query = query.filter(Call.customer_name.ilike(f"%{customer_name}%"))
    if phone:
        query = query.filter(Call.phone.ilike(f"%{phone}%"))
    if status:
        query = query.filter(Call.status == status)
    if priority:
        query = query.filter(Call.priority == priority)
    if campaign:
        query = query.filter(Call.campaign.ilike(f"%{campaign}%"))

    total = query.count()
    results = query.offset(skip).limit(limit).all()

    return results

# -------------------------
# Employee: get own calls
# -------------------------
@router.get("/my", response_model=List[CallResponse])
def my_calls(db: Session = Depends(get_db), current_user=Depends(require_employee)):
    return db.query(Call).filter(Call.assigned_to_id == current_user.id).all()

# -------------------------
# Create call (manager)
# -------------------------
@router.post("/", response_model=CallResponse)
def add_call(call: CallCreate, db: Session = Depends(get_db), current_user=Depends(require_manager)):
    # Validate priority
    if call.priority not in Priority.__members__:
        raise HTTPException(status_code=400, detail=f"Priority must be one of {[p.name for p in Priority]}")

    # Validate campaign: either enum or dynamic
    valid_campaigns = [c.value for c in Campaign] + dynamic_campaigns
    if call.campaign not in valid_campaigns:
        raise HTTPException(status_code=400, detail=f"Campaign must be one of {valid_campaigns}")

    new_call = create_call(db, call)

    # -------------------------
    # Audit log
    # -------------------------
    log_manager_action(
        db,
        manager_id=current_user.id,
        action_type="CREATE_CALL",
        details=f"Call '{new_call.customer_name}' created"
    )

    return new_call

# -------------------------
# Update call status (employee)
# -------------------------
@router.patch("/{call_id}/update", response_model=CallResponse)
def employee_update_call(
    call_id: int,
    status: str = Body(None),
    start_time: datetime = Body(None),
    end_time: datetime = Body(None),
    duration: int = Body(None),
    remarks: str = Body(None),
    db: Session = Depends(get_db),
    current_user=Depends(require_employee)
):
    # Fetch the call
    call = db.query(Call).filter(Call.id == call_id, Call.assigned_to_id == current_user.id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    # Update status if provided
    if status:
        if status not in CallStatus.__members__:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {[s.name for s in CallStatus]}")
        call.status = CallStatus[status]

    # Update other allowed fields
    if start_time:
        call.start_time = start_time
    if end_time:
        call.end_time = end_time
    if duration is not None:
        call.duration = duration
    if remarks:
        call.remarks = remarks

    db.commit()
    db.refresh(call)

    return call

# -------------------------
# Delete call (manager)
# -------------------------
@router.delete("/{call_id}", response_model=CallResponse)
def remove_call(call_id: int, db: Session = Depends(get_db), current_user=Depends(require_manager)):
    call = delete_call(db, call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    # -------------------------
    # Audit log
    # -------------------------
    log_manager_action(
        db,
        manager_id=current_user.id,
        action_type="DELETE_CALL",
        details=f"Call '{call.customer_name}' deleted"
    )

    return call

# -------------------------
# Bulk upload (manager)
# -------------------------
@router.post("/bulk")
def bulk_upload_calls(file: UploadFile, db: Session = Depends(get_db), current_user=Depends(require_manager)):
    # Read CSV or Excel
    if file.filename.endswith(".csv"):
        df = pd.read_csv(file.file)
    else:
        df = pd.read_excel(file.file)

    df.columns = df.columns.str.strip()  # remove spaces

    calls_created = []
    for _, row in df.iterrows():
        call = Call(
            customer_name=row["customer_name"],
            phone=row["phone"],
            priority=row["priority"],
            campaign=row["campaign"],
            remarks=row.get("remarks"),
        )
        db.add(call)
        db.commit()
        db.refresh(call)
        calls_created.append(call)

        # -------------------------
        # Audit log
        # -------------------------
        log_manager_action(
            db,
            manager_id=current_user.id,
            action_type="BULK_UPLOAD_CALL",
            details=f"Call '{call.customer_name}' created via bulk upload"
        )

    return {"message": f"{len(calls_created)} calls uploaded successfully"}

# -------------------------
# Assign call (manager)
# -------------------------
@router.patch("/{call_id}/assign")
def assign_call(call_id: int, employee_id: int, db: Session = Depends(get_db), current_user=Depends(require_manager)):
    # Check if call exists
    call = db.query(Call).filter(Call.id == call_id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    # Check if employee exists
    employee = db.query(User).filter(User.id == employee_id, User.role == "employee").first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Assign call
    call.assigned_to_id = employee.id
    db.commit()
    db.refresh(call)

    # -------------------------
    # Audit log
    # -------------------------
    log_manager_action(
        db,
        manager_id=current_user.id,
        action_type="ASSIGN_CALL",
        details=f"Call '{call.customer_name}' assigned to {employee.name}"
    )

    return {
        "id": call.id,
        "customer_name": call.customer_name,
        "phone": call.phone,
        "status": call.status.value,
        "priority": call.priority.value if call.priority else None,
        "campaign": call.campaign,
        "remarks": call.remarks,
        "assigned_to": employee.name
    }

@router.get("/incomplete", response_model=List[CallResponse])
def incomplete_calls(
    db: Session = Depends(get_db),
    current_user=Depends(require_manager),
    skip: int = 0,
    limit: int = 20
):
    query = db.query(Call).filter(Call.status != CallStatus.CONNECTED)
    total = query.count()
    calls = query.offset(skip).limit(limit).all()
    return calls

@router.get("/active-work", response_model=List[CallResponse])
def active_work(
    db: Session = Depends(get_db),
    current_user=Depends(require_manager),
    skip: int = 0,
    limit: int = 20
):
    query = db.query(Call).filter(Call.assigned_to_id.isnot(None), Call.status != CallStatus.CONNECTED)
    total = query.count()
    calls = query.offset(skip).limit(limit).all()
    return calls

@router.get("/my-progress")
def my_progress(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user=Depends(require_employee)):
    # All calls assigned to this employee
    active_calls = db.query(Call).filter(Call.assigned_to_id == current_user.id).offset(skip).limit(limit).all()
    
    # Serialize calls
    calls_serialized = [CallResponse.from_orm(c) for c in active_calls]

    # Stats
    total_calls = db.query(Call).filter(Call.assigned_to_id == current_user.id).count()
    completed_calls = db.query(Call).filter(Call.assigned_to_id == current_user.id, Call.status == CallStatus.CONNECTED).count()
    pending_calls = db.query(Call).filter(Call.assigned_to_id == current_user.id, Call.status != CallStatus.CONNECTED).count()

    return {
        "total_calls": total_calls,
        "completed_calls": completed_calls,
        "pending_calls": pending_calls,
        "calls": calls_serialized
    }

@router.get("/employees", response_model=List[dict])
def get_employees(
    db: Session = Depends(get_db),
    current_user=Depends(require_manager),  # or you can include chief in dependency
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    name: str = Query(None, description="Filter by employee name"),
    email: str = Query(None, description="Filter by email"),
    phone: str = Query(None, description="Filter by phone number"),
    role: str = Query(None, description="Filter by role (employee, manager, chief)")
):
    query = db.query(User)

    # Only employees (optional: manager/chief can also see)
    if role:
        if role not in ["employee", "manager", "chief"]:
            raise HTTPException(status_code=400, detail="Invalid role filter")
        query = query.filter(User.role == role)
    else:
        # Default: show only employees
        query = query.filter(User.role == "employee")

    # Apply search filters
    if name:
        query = query.filter(User.name.ilike(f"%{name}%"))
    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))
    if phone:
        query = query.filter(User.phone.ilike(f"%{phone}%"))

    total = query.count()
    results = query.offset(skip).limit(limit).all()

    # Return a list of dictionaries
    employees_list = [
        {
            "id": emp.id,
            "name": emp.name,
            "email": emp.email,
            "phone": emp.phone,
            "role": emp.role.value if hasattr(emp.role, "value") else emp.role
        }
        for emp in results
    ]

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "employees": employees_list
    }

@router.post("/auto-assign")
def auto_assign_calls(
    strategy: str = Query(..., description="Strategy: round_robin, load_based, priority_first, campaign_focused"),
    db: Session = Depends(get_db),
    current_user=Depends(require_manager)
):
    # Fetch unassigned calls
    unassigned_calls = db.query(Call).filter(
        Call.assigned_to_id.is_(None),
        Call.status != CallStatus.CONNECTED
    ).order_by(Call.priority.desc()).all()  # optional: sort by priority
    
    if not unassigned_calls:
        return {"message": "No unassigned calls available"}

    # Fetch available employees
    employees = db.query(User).filter(User.role == "employee").all()
    if not employees:
        raise HTTPException(status_code=400, detail="No employees found for assignment")

    assignment_results = []

    if strategy == "round_robin":
        idx = 0
        for call in unassigned_calls:
            employee = employees[idx % len(employees)]
            call.assigned_to_id = employee.id
            assignment_results.append({"call_id": call.id, "assigned_to": employee.name})
            idx += 1

    elif strategy == "load_based":
        for call in unassigned_calls:
            # Count active calls for each employee
            employee_load = [
                (emp, db.query(Call).filter(Call.assigned_to_id == emp.id, Call.status != CallStatus.CONNECTED).count())
                for emp in employees
            ]
            # Select employee with minimum active calls
            employee = min(employee_load, key=lambda x: x[1])[0]
            call.assigned_to_id = employee.id
            assignment_results.append({"call_id": call.id, "assigned_to": employee.name})

    elif strategy == "priority_first":
        # Already sorted by priority desc
        idx = 0
        for call in unassigned_calls:
            employee = employees[idx % len(employees)]
            call.assigned_to_id = employee.id
            assignment_results.append({"call_id": call.id, "assigned_to": employee.name})
            idx += 1

    elif strategy == "campaign_focused":
        # Example: assign based on campaign expertise stored in employee.campaigns (list)
        for call in unassigned_calls:
            employee = next((e for e in employees if hasattr(e, "campaigns") and call.campaign in e.campaigns), None)
            if not employee:
                # fallback to round-robin if no campaign match
                employee = employees[0]
            call.assigned_to_id = employee.id
            assignment_results.append({"call_id": call.id, "assigned_to": employee.name})
    else:
        raise HTTPException(status_code=400, detail="Invalid strategy")

    db.commit()
    return {"assigned_calls": assignment_results, "strategy": strategy}