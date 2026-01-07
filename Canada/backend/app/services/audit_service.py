"""
Audit Logging Service
Provides comprehensive audit trail for compliance
"""
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
import uuid
import json


class AuditEventType(str, Enum):
    CHAT_STARTED = "chat_started"
    CHAT_MESSAGE = "chat_message"
    INTENT_DETECTED = "intent_detected"
    ABSENCE_REQUESTED = "absence_requested"
    POLICY_VALIDATED = "policy_validated"
    AUTO_APPROVED = "auto_approved"
    ESCALATED = "escalated"
    ADVISOR_ACTION = "advisor_action"
    HRIS_UPDATED = "hris_updated"
    ERROR = "error"


class AuditLog:
    """Individual audit log entry"""
    
    def __init__(
        self,
        event_type: AuditEventType,
        employee_id: str,
        action: str,
        details: Dict[str, Any],
        session_id: Optional[str] = None,
        handled_by: str = "AI",
        decision_reason: Optional[str] = None
    ):
        self.log_id = f"LOG-{uuid.uuid4().hex[:8].upper()}"
        self.timestamp = datetime.now()
        self.event_type = event_type
        self.employee_id = employee_id
        self.action = action
        self.details = details
        self.session_id = session_id
        self.handled_by = handled_by
        self.decision_reason = decision_reason
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "log_id": self.log_id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type.value,
            "employee_id": self.employee_id,
            "action": self.action,
            "details": self.details,
            "session_id": self.session_id,
            "handled_by": self.handled_by,
            "decision_reason": self.decision_reason
        }


class AuditService:
    """
    Audit logging service for compliance and transparency
    """
    
    def __init__(self):
        self._logs: List[AuditLog] = []
        self._session_logs: Dict[str, List[AuditLog]] = {}
    
    def log_event(
        self,
        event_type: AuditEventType,
        employee_id: str,
        action: str,
        details: Dict[str, Any],
        session_id: Optional[str] = None,
        handled_by: str = "AI",
        decision_reason: Optional[str] = None
    ) -> AuditLog:
        """Log an audit event"""
        log = AuditLog(
            event_type=event_type,
            employee_id=employee_id,
            action=action,
            details=details,
            session_id=session_id,
            handled_by=handled_by,
            decision_reason=decision_reason
        )
        
        self._logs.append(log)
        
        if session_id:
            if session_id not in self._session_logs:
                self._session_logs[session_id] = []
            self._session_logs[session_id].append(log)
        
        return log
    
    def log_chat_started(
        self,
        session_id: str,
        employee_id: str,
        language: str
    ) -> AuditLog:
        """Log chat session start"""
        return self.log_event(
            event_type=AuditEventType.CHAT_STARTED,
            employee_id=employee_id,
            action="Chat session initiated",
            details={"language": language},
            session_id=session_id
        )
    
    def log_chat_message(
        self,
        session_id: str,
        employee_id: str,
        message: str,
        role: str
    ) -> AuditLog:
        """Log a chat message"""
        return self.log_event(
            event_type=AuditEventType.CHAT_MESSAGE,
            employee_id=employee_id,
            action=f"{role.capitalize()} message",
            details={"message": message, "role": role},
            session_id=session_id
        )
    
    def log_intent_detected(
        self,
        session_id: str,
        employee_id: str,
        intent: str,
        confidence: float,
        extracted_data: Dict[str, Any]
    ) -> AuditLog:
        """Log intent detection"""
        return self.log_event(
            event_type=AuditEventType.INTENT_DETECTED,
            employee_id=employee_id,
            action=f"Intent detected: {intent}",
            details={
                "intent": intent,
                "confidence": confidence,
                "extracted_data": extracted_data
            },
            session_id=session_id,
            decision_reason=f"AI detected intent '{intent}' with {confidence:.0%} confidence"
        )
    
    def log_absence_request(
        self,
        session_id: str,
        employee_id: str,
        request_id: str,
        absence_date: str,
        reason: str
    ) -> AuditLog:
        """Log absence request creation"""
        return self.log_event(
            event_type=AuditEventType.ABSENCE_REQUESTED,
            employee_id=employee_id,
            action="Absence request created",
            details={
                "request_id": request_id,
                "date": absence_date,
                "reason": reason
            },
            session_id=session_id
        )
    
    def log_policy_validation(
        self,
        session_id: str,
        employee_id: str,
        request_id: str,
        validation_result: Dict[str, Any]
    ) -> AuditLog:
        """Log policy validation result"""
        return self.log_event(
            event_type=AuditEventType.POLICY_VALIDATED,
            employee_id=employee_id,
            action="Policy validation completed",
            details={
                "request_id": request_id,
                **validation_result
            },
            session_id=session_id,
            decision_reason=validation_result.get("recommendation")
        )
    
    def log_auto_approval(
        self,
        session_id: str,
        employee_id: str,
        request_id: str,
        reason: str
    ) -> AuditLog:
        """Log auto-approval"""
        return self.log_event(
            event_type=AuditEventType.AUTO_APPROVED,
            employee_id=employee_id,
            action="Request auto-approved",
            details={"request_id": request_id},
            session_id=session_id,
            handled_by="AI",
            decision_reason=reason
        )
    
    def log_escalation(
        self,
        session_id: str,
        employee_id: str,
        request_id: str,
        reason: str
    ) -> AuditLog:
        """Log escalation to human advisor"""
        return self.log_event(
            event_type=AuditEventType.ESCALATED,
            employee_id=employee_id,
            action="Request escalated to advisor",
            details={"request_id": request_id, "reason": reason},
            session_id=session_id,
            handled_by="AI",
            decision_reason=reason
        )
    
    def log_advisor_action(
        self,
        request_id: str,
        employee_id: str,
        advisor_id: str,
        action: str,
        notes: Optional[str] = None
    ) -> AuditLog:
        """Log advisor action on escalated request"""
        return self.log_event(
            event_type=AuditEventType.ADVISOR_ACTION,
            employee_id=employee_id,
            action=f"Advisor {action}",
            details={
                "request_id": request_id,
                "advisor_id": advisor_id,
                "notes": notes
            },
            handled_by="HUMAN",
            decision_reason=f"Human advisor {action}: {notes or 'No notes'}"
        )
    
    def log_hris_update(
        self,
        session_id: str,
        employee_id: str,
        request_id: str,
        hris_record_id: str
    ) -> AuditLog:
        """Log HRIS system update"""
        return self.log_event(
            event_type=AuditEventType.HRIS_UPDATED,
            employee_id=employee_id,
            action="HRIS record created",
            details={
                "request_id": request_id,
                "hris_record_id": hris_record_id
            },
            session_id=session_id
        )
    
    def get_logs(
        self,
        employee_id: Optional[str] = None,
        session_id: Optional[str] = None,
        event_type: Optional[AuditEventType] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get audit logs with filtering"""
        logs = self._logs
        
        if employee_id:
            logs = [l for l in logs if l.employee_id == employee_id]
        
        if session_id:
            logs = self._session_logs.get(session_id, [])
        
        if event_type:
            logs = [l for l in logs if l.event_type == event_type]
        
        # Sort by timestamp descending
        logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)
        
        # Apply pagination
        logs = logs[offset:offset + limit]
        
        return [log.to_dict() for log in logs]
    
    def get_session_transcript(self, session_id: str) -> List[Dict[str, Any]]:
        """Get full transcript for a session"""
        logs = self._session_logs.get(session_id, [])
        return [log.to_dict() for log in logs]
    
    def export_logs(
        self,
        session_id: Optional[str] = None,
        format: str = "json"
    ) -> str:
        """Export logs as JSON or text"""
        if session_id:
            logs = self.get_session_transcript(session_id)
        else:
            logs = [log.to_dict() for log in self._logs]
        
        if format == "json":
            return json.dumps(logs, indent=2, default=str)
        else:
            lines = []
            for log in logs:
                lines.append(
                    f"[{log['timestamp']}] {log['event_type']}: {log['action']}"
                )
                if log.get('decision_reason'):
                    lines.append(f"  → {log['decision_reason']}")
            return "\n".join(lines)


# Singleton instance
audit_service = AuditService()
