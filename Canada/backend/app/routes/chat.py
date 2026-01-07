"""
Chat API Routes
Handles chat session management and message processing
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime

from ..models.schemas import (
    ChatStartRequest,
    ChatStartResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    Language
)
from ..agents.workflow import workflow_orchestrator

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/start", response_model=ChatStartResponse)
async def start_chat_session(request: ChatStartRequest):
    """
    Start a new chat session for an employee
    
    - **employee_id**: Employee ID (e.g., AC12345)
    - **language**: Preferred language (EN or FR)
    """
    try:
        result = await workflow_orchestrator.start_session(
            employee_id=request.employee_id,
            language=request.language.value
        )
        
        return ChatStartResponse(
            session_id=result["session_id"],
            welcome_message=result["welcome_message"],
            language=Language(result["language"])
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(request: ChatMessageRequest):
    """
    Send a message in an existing chat session
    
    - **session_id**: Active chat session ID
    - **message**: User message content
    - **language**: Optional language override
    """
    try:
        result = await workflow_orchestrator.process_message(
            session_id=request.session_id,
            message=request.message,
            language=request.language.value if request.language else None
        )
        
        if "error" in result and result.get("error") == "Session not found":
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        return ChatMessageResponse(
            session_id=request.session_id,
            response=result.get("response", ""),
            requires_confirmation=result.get("requires_confirmation", False),
            confirmation_data=result.get("confirmation_data"),
            escalated=result.get("escalated", False),
            workflow_step=result.get("workflow_step"),
            timestamp=datetime.now()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}")
async def get_session_info(session_id: str):
    """
    Get current session information and workflow state
    """
    state = workflow_orchestrator.get_session_state(session_id)
    
    if "error" in state:
        raise HTTPException(status_code=404, detail=state["error"])
    
    return state


@router.get("/session/{session_id}/workflow")
async def get_workflow_visualization(session_id: str):
    """
    Get workflow visualization data for a session
    """
    state = workflow_orchestrator.get_session_state(session_id)
    
    if "error" in state:
        raise HTTPException(status_code=404, detail=state["error"])
    
    # Build workflow steps for visualization
    all_steps = [
        {"id": "start", "name": "Start", "description": "Session initiated"},
        {"id": "identify_intent", "name": "Identify Intent", "description": "Detect user intent"},
        {"id": "collect_info", "name": "Collect Information", "description": "Gather required details"},
        {"id": "validate_policy", "name": "Validate Policy", "description": "Check against HR policies"},
        {"id": "update_hris", "name": "Update HRIS", "description": "Record in HR system"},
        {"id": "confirm_completion", "name": "Confirm", "description": "Confirm completion"},
        {"id": "escalate", "name": "Escalate", "description": "Forward to advisor"},
        {"id": "generate_response", "name": "Respond", "description": "Generate response"}
    ]
    
    history = state.get("workflow_history", ["start"])
    current = state.get("current_step", "start")
    
    steps = []
    for step in all_steps:
        status = "pending"
        if step["id"] in history:
            status = "completed"
        if step["id"] == current:
            status = "active"
        
        handled_by = "AI"
        if step["id"] == "escalate":
            handled_by = "HUMAN" if state.get("decision") == "escalate" else "AI"
        
        steps.append({
            **step,
            "status": status,
            "handled_by": handled_by
        })
    
    return {
        "session_id": session_id,
        "current_step": current,
        "steps": steps,
        "is_complete": state.get("is_complete", False),
        "outcome": state.get("decision")
    }
