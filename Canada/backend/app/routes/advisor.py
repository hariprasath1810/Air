"""
Advisor Console API Routes
Handles escalation management for HR advisors
"""
from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime

from ..models.schemas import (
    PendingRequest,
    AdvisorAction,
    AdvisorActionResponse
)
from ..models.absence import (
    get_pending_escalations,
    get_absence_request,
    approve_escalation,
    reject_escalation,
    AbsenceStatus
)
from ..models.employee import get_employee
from ..services.hris_service import hris_service
from ..services.audit_service import audit_service

router = APIRouter(prefix="/advisor", tags=["Advisor Console"])


@router.get("/pending", response_model=List[PendingRequest])
async def get_pending_requests():
    """
    Get all pending escalated requests for advisor review
    """
    escalations = get_pending_escalations()
    
    result = []
    for request in escalations:
        employee = get_employee(request.employee_id)
        
        result.append(PendingRequest(
            request_id=request.request_id,
            employee_id=request.employee_id,
            employee_name=employee.full_name if employee else "Unknown",
            request_type="absence",
            date=request.date,
            reason=request.reason.value,
            ai_recommendation="Approve with review" if request.ai_confidence > 0.5 else "Manual review required",
            confidence_score=request.ai_confidence,
            escalation_reason=request.escalation_reason or "Policy review required",
            transcript=request.transcript,
            created_at=request.created_at
        ))
    
    return result


@router.get("/request/{request_id}")
async def get_escalated_request_details(request_id: str):
    """
    Get detailed information about an escalated request
    """
    request = get_absence_request(request_id)
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if request.status != AbsenceStatus.ESCALATED:
        raise HTTPException(status_code=400, detail="Request is not escalated")
    
    employee = get_employee(request.employee_id)
    leave_balance = hris_service.check_sick_leave_balance(request.employee_id)
    absence_history = hris_service.get_absence_history(request.employee_id)
    
    return {
        "request": {
            "request_id": request.request_id,
            "employee_id": request.employee_id,
            "date": request.date.isoformat(),
            "reason": request.reason.value,
            "status": request.status.value,
            "notes": request.notes,
            "escalation_reason": request.escalation_reason,
            "ai_confidence": request.ai_confidence,
            "created_at": request.created_at.isoformat()
        },
        "employee": {
            "name": employee.full_name if employee else "Unknown",
            "department": employee.department if employee else "Unknown",
            "position": employee.position if employee else "Unknown",
            "hire_date": employee.hire_date.isoformat() if employee else None
        },
        "leave_balance": leave_balance,
        "absence_history": absence_history,
        "transcript": request.transcript,
        "ai_recommendation": {
            "action": "approve" if request.ai_confidence > 0.5 else "review",
            "confidence": request.ai_confidence,
            "reasoning": request.escalation_reason
        }
    }


@router.post("/action", response_model=AdvisorActionResponse)
async def take_action_on_request(action: AdvisorAction):
    """
    Approve or reject an escalated request
    
    - **request_id**: ID of the escalated request
    - **action**: Either 'approve' or 'reject'
    - **advisor_id**: ID of the advisor taking action
    - **notes**: Optional notes explaining the decision
    """
    request = get_absence_request(action.request_id)
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if request.status != AbsenceStatus.ESCALATED:
        raise HTTPException(status_code=400, detail="Request is not in escalated status")
    
    if action.action == "approve":
        updated = approve_escalation(
            request_id=action.request_id,
            advisor_id=action.advisor_id,
            notes=action.notes
        )
        
        # Record in HRIS
        if updated:
            hris_service.record_absence(
                employee_id=updated.employee_id,
                absence_date=updated.date,
                reason=updated.reason.value,
                shift_id=updated.shift_id,
                notes=f"Approved by advisor: {action.notes or 'No notes'}"
            )
        
        status_msg = "approved"
        message = f"Request {action.request_id} has been approved."
        
    else:  # reject
        updated = reject_escalation(
            request_id=action.request_id,
            advisor_id=action.advisor_id,
            notes=action.notes
        )
        status_msg = "rejected"
        message = f"Request {action.request_id} has been rejected."
    
    if not updated:
        raise HTTPException(status_code=500, detail="Failed to update request")
    
    # Log advisor action
    audit_service.log_advisor_action(
        request_id=action.request_id,
        employee_id=updated.employee_id,
        advisor_id=action.advisor_id,
        action=action.action,
        notes=action.notes
    )
    
    return AdvisorActionResponse(
        request_id=action.request_id,
        action=action.action,
        status=status_msg,
        message=message
    )


@router.get("/stats")
async def get_advisor_stats():
    """
    Get statistics for the advisor dashboard
    """
    all_escalations = get_pending_escalations()
    
    # In a real system, you'd query historical data
    return {
        "pending_count": len(all_escalations),
        "today_processed": 0,  # Would come from audit log
        "avg_resolution_time": "15 minutes",  # Mock data
        "automation_rate": 0.75,  # 75% handled by AI
        "escalation_reasons": {
            "high_absence_frequency": 2,
            "low_leave_balance": 1,
            "policy_exception": 1
        }
    }
