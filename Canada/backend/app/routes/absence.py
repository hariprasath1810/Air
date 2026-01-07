"""
Absence API Routes
Direct absence reporting and status endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from datetime import datetime

from ..models.schemas import (
    AbsenceReportRequest,
    AbsenceReportResponse,
    RequestStatus,
    HandledBy
)
from ..models.absence import (
    create_absence_request,
    update_absence_status,
    get_absence_request,
    get_all_requests,
    AbsenceStatus,
    AbsenceReason
)
from ..services.hris_service import hris_service
from ..services.policy_engine import policy_engine, PolicyResult
from ..services.audit_service import audit_service, AuditEventType

router = APIRouter(prefix="/absence", tags=["Absence"])


@router.post("/report", response_model=AbsenceReportResponse)
async def report_absence(request: AbsenceReportRequest):
    """
    Report an absence directly (bypasses chat flow)
    
    - **employee_id**: Employee ID
    - **date**: Absence date
    - **reason**: Reason for absence
    - **shift_id**: Optional shift ID
    - **notes**: Optional notes
    """
    try:
        # Get leave balance
        leave_balance = hris_service.check_sick_leave_balance(request.employee_id)
        
        # Validate against policies
        validation = policy_engine.validate_absence_request(
            employee_id=request.employee_id,
            absence_date=request.date,
            reason=request.reason.value
        )
        
        # Create absence request
        absence_request = create_absence_request(
            employee_id=request.employee_id,
            absence_date=request.date,
            reason=AbsenceReason(request.reason.value),
            notes=request.notes,
            shift_id=request.shift_id,
            language=request.language.value
        )
        
        # Determine status based on validation
        if validation.result == PolicyResult.APPROVED:
            update_absence_status(
                request_id=absence_request.request_id,
                status=AbsenceStatus.APPROVED,
                handled_by="AI"
            )
            status = RequestStatus.APPROVED
            handled_by = HandledBy.AI
            confirmation = f"Your absence for {request.date} has been approved and recorded."
            escalation_reason = None
            
            # Record in HRIS
            hris_service.record_absence(
                employee_id=request.employee_id,
                absence_date=request.date,
                reason=request.reason.value,
                shift_id=request.shift_id,
                notes=request.notes
            )
        else:
            update_absence_status(
                request_id=absence_request.request_id,
                status=AbsenceStatus.ESCALATED,
                handled_by="AI",
                escalation_reason=validation.escalation_reason
            )
            status = RequestStatus.ESCALATED
            handled_by = HandledBy.AI
            confirmation = f"Your absence request for {request.date} has been submitted for review."
            escalation_reason = validation.escalation_reason
        
        return AbsenceReportResponse(
            request_id=absence_request.request_id,
            employee_id=request.employee_id,
            date=request.date,
            reason=request.reason,
            status=status,
            handled_by=handled_by,
            confirmation_message=confirmation,
            escalation_reason=escalation_reason,
            created_at=datetime.now()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/request/{request_id}")
async def get_absence_status(request_id: str):
    """
    Get status of an absence request
    """
    request = get_absence_request(request_id)
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return {
        "request_id": request.request_id,
        "employee_id": request.employee_id,
        "date": request.date.isoformat(),
        "reason": request.reason.value,
        "status": request.status.value,
        "handled_by": request.handled_by,
        "escalation_reason": request.escalation_reason,
        "created_at": request.created_at.isoformat(),
        "updated_at": request.updated_at.isoformat()
    }


@router.get("/employee/{employee_id}")
async def get_employee_absences(employee_id: str):
    """
    Get all absence requests for an employee
    """
    requests = get_all_requests(employee_id=employee_id)
    
    return {
        "employee_id": employee_id,
        "total": len(requests),
        "requests": [
            {
                "request_id": r.request_id,
                "date": r.date.isoformat(),
                "reason": r.reason.value,
                "status": r.status.value,
                "handled_by": r.handled_by,
                "created_at": r.created_at.isoformat()
            }
            for r in requests
        ]
    }


@router.get("/leave-balance/{employee_id}")
async def get_leave_balance(employee_id: str):
    """
    Get leave balance for an employee
    """
    balance = hris_service.check_sick_leave_balance(employee_id)
    
    return {
        "employee_id": employee_id,
        **balance
    }
