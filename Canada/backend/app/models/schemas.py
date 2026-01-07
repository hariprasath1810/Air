"""
Pydantic schemas for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime, date
from enum import Enum


class Language(str, Enum):
    EN = "EN"
    FR = "FR"


class AbsenceReason(str, Enum):
    SICK = "sick"
    PERSONAL = "personal"
    FAMILY_EMERGENCY = "family_emergency"
    BEREAVEMENT = "bereavement"
    OTHER = "other"


class RequestStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class HandledBy(str, Enum):
    AI = "AI"
    HUMAN = "HUMAN"


# Chat Models
class ChatStartRequest(BaseModel):
    employee_id: str = Field(..., description="Employee ID")
    language: Language = Field(default=Language.EN, description="Preferred language")


class ChatStartResponse(BaseModel):
    session_id: str
    welcome_message: str
    language: Language


class ChatMessageRequest(BaseModel):
    session_id: str = Field(..., description="Chat session ID")
    message: str = Field(..., description="User message")
    language: Optional[Language] = Field(default=None, description="Override language")


class ChatMessageResponse(BaseModel):
    session_id: str
    response: str
    requires_confirmation: bool = False
    confirmation_data: Optional[dict] = None
    escalated: bool = False
    workflow_step: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


# Absence Models
class AbsenceReportRequest(BaseModel):
    employee_id: str
    date: date
    reason: AbsenceReason
    shift_id: Optional[str] = None
    notes: Optional[str] = None
    language: Language = Language.EN


class AbsenceReportResponse(BaseModel):
    request_id: str
    employee_id: str
    date: date
    reason: AbsenceReason
    status: RequestStatus
    handled_by: HandledBy
    confirmation_message: str
    escalation_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


# Escalation Models
class EscalationRequest(BaseModel):
    request_id: str
    reason: str
    session_id: str
    employee_id: str
    original_request: dict


class EscalationResponse(BaseModel):
    escalation_id: str
    status: str
    message: str
    advisor_assigned: Optional[str] = None


# Advisor Console Models
class PendingRequest(BaseModel):
    request_id: str
    employee_id: str
    employee_name: str
    request_type: str
    date: date
    reason: str
    ai_recommendation: str
    confidence_score: float
    escalation_reason: str
    transcript: List[dict]
    created_at: datetime


class AdvisorAction(BaseModel):
    request_id: str
    action: Literal["approve", "reject"]
    advisor_id: str
    notes: Optional[str] = None


class AdvisorActionResponse(BaseModel):
    request_id: str
    action: str
    status: str
    message: str


# Audit Models
class AuditLog(BaseModel):
    log_id: str
    timestamp: datetime
    event_type: str
    employee_id: str
    action: str
    details: dict
    handled_by: HandledBy
    decision_reason: Optional[str] = None


class AuditLogsResponse(BaseModel):
    logs: List[AuditLog]
    total_count: int
    page: int
    page_size: int


# Workflow Visualization
class WorkflowStep(BaseModel):
    step_id: str
    name: str
    status: Literal["pending", "active", "completed", "skipped"]
    handled_by: HandledBy
    timestamp: Optional[datetime] = None
    details: Optional[str] = None


class WorkflowVisualization(BaseModel):
    session_id: str
    current_step: str
    steps: List[WorkflowStep]
    is_complete: bool
    outcome: Optional[str] = None
