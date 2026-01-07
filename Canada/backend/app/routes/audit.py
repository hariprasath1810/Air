"""
Audit & Logs API Routes
Provides access to audit logs for compliance and transparency
"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from typing import Optional, List
from datetime import datetime

from ..models.schemas import AuditLog, AuditLogsResponse
from ..services.audit_service import audit_service, AuditEventType

router = APIRouter(prefix="/audit", tags=["Audit & Logs"])


@router.get("/logs", response_model=AuditLogsResponse)
async def get_audit_logs(
    employee_id: Optional[str] = Query(None, description="Filter by employee ID"),
    session_id: Optional[str] = Query(None, description="Filter by session ID"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page")
):
    """
    Get paginated audit logs with optional filters
    
    - **employee_id**: Filter logs by employee
    - **session_id**: Filter logs by chat session
    - **event_type**: Filter by event type
    - **page**: Page number (1-indexed)
    - **page_size**: Number of items per page (max 100)
    """
    try:
        event_type_enum = None
        if event_type:
            try:
                event_type_enum = AuditEventType(event_type)
            except ValueError:
                pass
        
        offset = (page - 1) * page_size
        
        logs = audit_service.get_logs(
            employee_id=employee_id,
            session_id=session_id,
            event_type=event_type_enum,
            limit=page_size,
            offset=offset
        )
        
        # Convert to response format
        audit_logs = []
        for log in logs:
            audit_logs.append(AuditLog(
                log_id=log["log_id"],
                timestamp=datetime.fromisoformat(log["timestamp"]),
                event_type=log["event_type"],
                employee_id=log["employee_id"],
                action=log["action"],
                details=log["details"],
                handled_by=log["handled_by"],
                decision_reason=log.get("decision_reason")
            ))
        
        return AuditLogsResponse(
            logs=audit_logs,
            total_count=len(audit_logs),  # In production, this would be actual total
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/transcript")
async def get_session_transcript(session_id: str):
    """
    Get complete transcript for a chat session
    """
    logs = audit_service.get_session_transcript(session_id)
    
    if not logs:
        raise HTTPException(status_code=404, detail="Session not found or no logs available")
    
    # Filter to chat messages only
    messages = [
        {
            "timestamp": log["timestamp"],
            "role": log["details"].get("role", "unknown"),
            "message": log["details"].get("message", "")
        }
        for log in logs
        if log["event_type"] == "chat_message"
    ]
    
    return {
        "session_id": session_id,
        "message_count": len(messages),
        "messages": messages
    }


@router.get("/session/{session_id}/full")
async def get_full_session_log(session_id: str):
    """
    Get complete audit log for a session (all events)
    """
    logs = audit_service.get_session_transcript(session_id)
    
    if not logs:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "event_count": len(logs),
        "events": logs
    }


@router.get("/export/{session_id}")
async def export_session_log(
    session_id: str,
    format: str = Query("json", description="Export format: json or text")
):
    """
    Export session logs in JSON or text format
    """
    if format not in ["json", "text"]:
        raise HTTPException(status_code=400, detail="Format must be 'json' or 'text'")
    
    export_data = audit_service.export_logs(session_id=session_id, format=format)
    
    if not export_data or export_data in ["[]", ""]:
        raise HTTPException(status_code=404, detail="No logs found for session")
    
    if format == "text":
        return PlainTextResponse(
            content=export_data,
            media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="session_{session_id}.txt"'}
        )
    
    return {
        "session_id": session_id,
        "format": format,
        "data": export_data
    }


@router.get("/event-types")
async def get_event_types():
    """
    Get list of available audit event types
    """
    return {
        "event_types": [
            {"value": e.value, "description": e.name.replace("_", " ").title()}
            for e in AuditEventType
        ]
    }


@router.get("/summary")
async def get_audit_summary():
    """
    Get summary statistics from audit logs
    """
    all_logs = audit_service.get_logs(limit=1000)
    
    # Calculate statistics
    event_counts = {}
    handled_by_ai = 0
    handled_by_human = 0
    
    for log in all_logs:
        event_type = log.get("event_type", "unknown")
        event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        if log.get("handled_by") == "AI":
            handled_by_ai += 1
        elif log.get("handled_by") == "HUMAN":
            handled_by_human += 1
    
    total_handled = handled_by_ai + handled_by_human
    
    return {
        "total_events": len(all_logs),
        "event_breakdown": event_counts,
        "automation_stats": {
            "handled_by_ai": handled_by_ai,
            "handled_by_human": handled_by_human,
            "automation_rate": handled_by_ai / total_handled if total_handled > 0 else 0
        }
    }
