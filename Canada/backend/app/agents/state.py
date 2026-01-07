"""
LangGraph Agent State Definition
Manages the state throughout the conversation workflow
"""
from typing import TypedDict, Optional, List, Dict, Any, Annotated
from datetime import date
from operator import add


class AgentState(TypedDict):
    """
    State object passed through the LangGraph workflow
    """
    # Session information
    session_id: str
    employee_id: str
    language: str
    
    # Conversation
    messages: Annotated[List[Dict[str, str]], add]
    current_message: str
    response: str
    
    # Intent & Extraction
    intent: Optional[str]
    intent_confidence: float
    extracted_data: Dict[str, Any]
    missing_fields: List[str]
    
    # Absence specific
    absence_date: Optional[str]
    absence_reason: Optional[str]
    shift_id: Optional[str]
    notes: Optional[str]
    
    # Validation & Decision
    policy_result: Optional[Dict[str, Any]]
    decision: Optional[str]  # approve, escalate, reject
    confidence_score: float
    escalation_reason: Optional[str]
    
    # Request tracking
    request_id: Optional[str]
    hris_record_id: Optional[str]
    
    # Workflow tracking
    current_step: str
    workflow_history: List[str]
    is_complete: bool
    requires_confirmation: bool
    
    # Error handling
    error: Optional[str]


def create_initial_state(
    session_id: str,
    employee_id: str,
    language: str = "EN"
) -> AgentState:
    """Create initial agent state for a new session"""
    return AgentState(
        session_id=session_id,
        employee_id=employee_id,
        language=language,
        messages=[],
        current_message="",
        response="",
        intent=None,
        intent_confidence=0.0,
        extracted_data={},
        missing_fields=[],
        absence_date=None,
        absence_reason=None,
        shift_id=None,
        notes=None,
        policy_result=None,
        decision=None,
        confidence_score=0.0,
        escalation_reason=None,
        request_id=None,
        hris_record_id=None,
        current_step="start",
        workflow_history=["start"],
        is_complete=False,
        requires_confirmation=False,
        error=None
    )
