"""
Absence request data models and storage
"""
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime, date
from enum import Enum
import uuid


class AbsenceStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class AbsenceReason(str, Enum):
    SICK = "sick"
    PERSONAL = "personal"
    FAMILY_EMERGENCY = "family_emergency"
    BEREAVEMENT = "bereavement"
    OTHER = "other"


class AbsenceRequest(BaseModel):
    """Absence request model"""
    request_id: str
    employee_id: str
    date: date
    reason: AbsenceReason
    status: AbsenceStatus = AbsenceStatus.PENDING
    handled_by: str = "AI"
    notes: Optional[str] = None
    shift_id: Optional[str] = None
    escalation_reason: Optional[str] = None
    ai_confidence: float = 1.0
    language: str = "EN"
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    approved_by: Optional[str] = None
    transcript: List[Dict] = []


# In-memory storage for POC
_absence_requests: Dict[str, AbsenceRequest] = {}
_escalated_requests: Dict[str, AbsenceRequest] = {}


def create_absence_request(
    employee_id: str,
    absence_date: date,
    reason: AbsenceReason,
    notes: Optional[str] = None,
    shift_id: Optional[str] = None,
    language: str = "EN",
    transcript: List[Dict] = []
) -> AbsenceRequest:
    """Create a new absence request"""
    request_id = f"AR-{uuid.uuid4().hex[:8].upper()}"
    request = AbsenceRequest(
        request_id=request_id,
        employee_id=employee_id,
        date=absence_date,
        reason=reason,
        notes=notes,
        shift_id=shift_id,
        language=language,
        transcript=transcript
    )
    _absence_requests[request_id] = request
    return request


def get_absence_request(request_id: str) -> Optional[AbsenceRequest]:
    """Get an absence request by ID"""
    return _absence_requests.get(request_id) or _escalated_requests.get(request_id)


def update_absence_status(
    request_id: str,
    status: AbsenceStatus,
    handled_by: str = "AI",
    escalation_reason: Optional[str] = None,
    approved_by: Optional[str] = None
) -> Optional[AbsenceRequest]:
    """Update the status of an absence request"""
    request = _absence_requests.get(request_id) or _escalated_requests.get(request_id)
    if request:
        request.status = status
        request.handled_by = handled_by
        request.updated_at = datetime.now()
        if escalation_reason:
            request.escalation_reason = escalation_reason
        if approved_by:
            request.approved_by = approved_by
        
        # Move to escalated if needed
        if status == AbsenceStatus.ESCALATED:
            _escalated_requests[request_id] = request
            if request_id in _absence_requests:
                del _absence_requests[request_id]
        
        return request
    return None


def get_pending_escalations() -> List[AbsenceRequest]:
    """Get all pending escalated requests for advisor console"""
    return [r for r in _escalated_requests.values() if r.status == AbsenceStatus.ESCALATED]


def get_all_requests(employee_id: Optional[str] = None) -> List[AbsenceRequest]:
    """Get all absence requests, optionally filtered by employee"""
    all_requests = list(_absence_requests.values()) + list(_escalated_requests.values())
    if employee_id:
        all_requests = [r for r in all_requests if r.employee_id == employee_id]
    return sorted(all_requests, key=lambda x: x.created_at, reverse=True)


def approve_escalation(request_id: str, advisor_id: str, notes: Optional[str] = None) -> Optional[AbsenceRequest]:
    """Approve an escalated request"""
    request = _escalated_requests.get(request_id)
    if request:
        request.status = AbsenceStatus.APPROVED
        request.handled_by = "HUMAN"
        request.approved_by = advisor_id
        request.updated_at = datetime.now()
        if notes:
            request.notes = f"{request.notes or ''}\nAdvisor: {notes}".strip()
        return request
    return None


def reject_escalation(request_id: str, advisor_id: str, notes: Optional[str] = None) -> Optional[AbsenceRequest]:
    """Reject an escalated request"""
    request = _escalated_requests.get(request_id)
    if request:
        request.status = AbsenceStatus.REJECTED
        request.handled_by = "HUMAN"
        request.approved_by = advisor_id
        request.updated_at = datetime.now()
        if notes:
            request.notes = f"{request.notes or ''}\nAdvisor: {notes}".strip()
        return request
    return None
