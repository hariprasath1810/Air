"""
LangGraph Workflow Orchestrator
Implements the HR absence reporting workflow
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, date
import uuid

from .state import AgentState, create_initial_state
from .gemini_client import gemini_client
from ..services.policy_engine import policy_engine, PolicyResult
from ..services.hris_service import hris_service
from ..services.audit_service import audit_service, AuditEventType
from ..models.absence import (
    create_absence_request,
    update_absence_status,
    AbsenceStatus,
    AbsenceReason
)
from ..models.employee import get_employee, get_employee_shifts


class HRWorkflowOrchestrator:
    """
    Workflow orchestrator for HR operations
    Simplified implementation for POC
    """
    
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
    
    async def _identify_intent(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Identify user intent and extract information"""
        message = state["current_message"]
        context = state["messages"]
        language = state["language"]
        
        # Use Gemini to detect intent and extract data
        result = await gemini_client.detect_intent_and_extract(
            message, context, language
        )
        
        # Log intent detection
        audit_service.log_intent_detected(
            session_id=state["session_id"],
            employee_id=state["employee_id"],
            intent=result["intent"],
            confidence=result["confidence"],
            extracted_data=result["extracted"]
        )
        
        # Update state
        state["intent"] = result["intent"]
        state["intent_confidence"] = result["confidence"]
        state["missing_fields"] = result.get("missing_fields", [])
        
        # Merge extracted data
        extracted = result.get("extracted", {})
        current_data = state.get("extracted_data") or {}
        
        for key, value in extracted.items():
            if value is not None:
                current_data[key] = value
                # Also update direct state fields
                if key == "date":
                    state["absence_date"] = value
                elif key == "reason":
                    state["absence_reason"] = value
                elif key == "shift_id":
                    state["shift_id"] = value
                elif key == "notes":
                    state["notes"] = value
        
        state["extracted_data"] = current_data
        state["current_step"] = "identify_intent"
        state["workflow_history"].append("identify_intent")
        
        return state
    
    async def _collect_info(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Collect missing information"""
        state["current_step"] = "collect_info"
        state["workflow_history"].append("collect_info")
        
        # Determine what's still missing
        required_fields = ["date", "reason"]
        missing = []
        
        extracted = state.get("extracted_data", {})
        for field in required_fields:
            if not extracted.get(field):
                missing.append(field)
        
        state["missing_fields"] = missing
        
        if not missing:
            state["requires_confirmation"] = True
        
        return state
    
    async def _validate_policy(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Validate request against policies"""
        state["current_step"] = "validate_policy"
        state["workflow_history"].append("validate_policy")
        
        employee_id = state["employee_id"]
        extracted = state.get("extracted_data", {})
        
        # Get employee info
        employee = get_employee(employee_id)
        
        # Parse absence date
        date_str = extracted.get("date", datetime.now().strftime("%Y-%m-%d"))
        try:
            absence_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            absence_date = datetime.now().date()
        
        # Get shift info
        shifts = get_employee_shifts(employee_id, absence_date)
        shift_start = shifts[0].start_time if shifts else None
        
        # Get leave balance
        leave_balance = hris_service.check_sick_leave_balance(employee_id)
        
        # Get absence history
        absence_history = hris_service.get_absence_history(employee_id)
        
        # Validate against policies
        validation = policy_engine.validate_absence_request(
            employee_id=employee_id,
            absence_date=absence_date,
            reason=extracted.get("reason", "other"),
            shift_start_time=shift_start,
            absence_history=absence_history,
            leave_balance=leave_balance,
            position=employee.position if employee else None
        )
        
        state["policy_result"] = validation.to_dict()
        state["confidence_score"] = validation.confidence
        
        # Log policy validation
        audit_service.log_policy_validation(
            session_id=state["session_id"],
            employee_id=employee_id,
            request_id=state.get("request_id", "pending"),
            validation_result=validation.to_dict()
        )
        
        # Determine decision
        if validation.result == PolicyResult.APPROVED:
            state["decision"] = "approve"
        elif validation.result == PolicyResult.ESCALATE:
            state["decision"] = "escalate"
            state["escalation_reason"] = validation.escalation_reason
        else:
            state["decision"] = "approve"
            state["requires_confirmation"] = True
        
        return state
    
    async def _update_hris(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Update HRIS system with approved absence"""
        state["current_step"] = "update_hris"
        state["workflow_history"].append("update_hris")
        
        employee_id = state["employee_id"]
        extracted = state.get("extracted_data", {})
        
        # Parse date
        date_str = extracted.get("date", datetime.now().strftime("%Y-%m-%d"))
        try:
            absence_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            absence_date = datetime.now().date()
        
        # Create absence request record
        reason_str = extracted.get("reason", "other")
        try:
            reason = AbsenceReason(reason_str)
        except ValueError:
            reason = AbsenceReason.OTHER
        
        absence_request = create_absence_request(
            employee_id=employee_id,
            absence_date=absence_date,
            reason=reason,
            notes=extracted.get("notes"),
            shift_id=extracted.get("shift_id"),
            language=state["language"],
            transcript=[
                {"role": m.get("role", "unknown"), "content": m.get("content", "")}
                for m in state.get("messages", [])
            ]
        )
        
        # Update status to approved
        update_absence_status(
            request_id=absence_request.request_id,
            status=AbsenceStatus.APPROVED,
            handled_by="AI"
        )
        
        state["request_id"] = absence_request.request_id
        
        # Record in HRIS
        hris_record = hris_service.record_absence(
            employee_id=employee_id,
            absence_date=absence_date,
            reason=reason_str,
            shift_id=extracted.get("shift_id"),
            notes=extracted.get("notes")
        )
        
        state["hris_record_id"] = hris_record["record_id"]
        
        # Log HRIS update
        audit_service.log_hris_update(
            session_id=state["session_id"],
            employee_id=employee_id,
            request_id=absence_request.request_id,
            hris_record_id=hris_record["record_id"]
        )
        
        # Log auto-approval
        audit_service.log_auto_approval(
            session_id=state["session_id"],
            employee_id=employee_id,
            request_id=absence_request.request_id,
            reason=state.get("policy_result", {}).get("recommendation", "All policies satisfied")
        )
        
        state["is_complete"] = True
        state["decision"] = "approve"
        
        return state
    
    async def _escalate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Escalate request to human advisor"""
        state["current_step"] = "escalate"
        state["workflow_history"].append("escalate")
        
        employee_id = state["employee_id"]
        extracted = state.get("extracted_data", {})
        
        # Parse date
        date_str = extracted.get("date", datetime.now().strftime("%Y-%m-%d"))
        try:
            absence_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            absence_date = datetime.now().date()
        
        # Create request with escalated status
        reason_str = extracted.get("reason", "other")
        try:
            reason = AbsenceReason(reason_str)
        except ValueError:
            reason = AbsenceReason.OTHER
        
        absence_request = create_absence_request(
            employee_id=employee_id,
            absence_date=absence_date,
            reason=reason,
            notes=extracted.get("notes"),
            shift_id=extracted.get("shift_id"),
            language=state["language"],
            transcript=[
                {"role": m.get("role", "unknown"), "content": m.get("content", "")}
                for m in state.get("messages", [])
            ]
        )
        
        update_absence_status(
            request_id=absence_request.request_id,
            status=AbsenceStatus.ESCALATED,
            handled_by="AI",
            escalation_reason=state.get("escalation_reason")
        )
        
        state["request_id"] = absence_request.request_id
        state["is_complete"] = True
        
        # Log escalation
        audit_service.log_escalation(
            session_id=state["session_id"],
            employee_id=employee_id,
            request_id=absence_request.request_id,
            reason=state.get("escalation_reason", "Policy review required")
        )
        
        return state
    
    async def _generate_response(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate conversational response"""
        state["current_step"] = "generate_response"
        state["workflow_history"].append("generate_response")
        
        # Generate response using Gemini
        response = await gemini_client.generate_response(
            state=state,
            language=state["language"]
        )
        
        state["response"] = response
        
        # Log response
        audit_service.log_chat_message(
            session_id=state["session_id"],
            employee_id=state["employee_id"],
            message=response,
            role="assistant"
        )
        
        return state
    
    async def _run_workflow(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Run the workflow steps"""
        # Step 1: Identify intent
        state = await self._identify_intent(state)
        
        intent = state.get("intent")
        missing = state.get("missing_fields", [])
        
        # Step 2: Handle based on intent
        if intent == "absence_report":
            if missing:
                # Need more info
                state = await self._collect_info(state)
            else:
                # Validate and process
                state = await self._validate_policy(state)
                
                if state.get("decision") == "escalate":
                    state = await self._escalate(state)
                elif state.get("decision") == "approve" and not state.get("requires_confirmation"):
                    state = await self._update_hris(state)
        
        elif intent == "confirmation":
            # User confirmed, process the request
            state = await self._validate_policy(state)
            
            if state.get("decision") == "escalate":
                state = await self._escalate(state)
            else:
                state = await self._update_hris(state)
        
        # DEBUG: Handle debug request
        elif state["current_message"].strip().upper() == "DEBUG":
            debug_info = gemini_client.get_debug_info()
            state["response"] = debug_info
            state["current_step"] = "debug"
            return state
        
        # Handle Overtime Request
        elif intent == "overtime_request":
            from ..models.employee import create_ot_request
            from datetime import datetime
            
            extracted = state.get("extracted_data", {})
            missing = state.get("missing_fields", [])
            
            if missing:
                # Need more info
                if "date" in missing:
                    state["response"] = "I can help you submit an overtime request. What date do you need to work overtime?"
                elif "hours" in missing:
                    state["response"] = "How many hours of overtime are you requesting?"
                elif "reason" in missing:
                    state["response"] = "Please provide a reason for this overtime request."
                state["current_step"] = "collect_ot_info"
            else:
                # Create OT request
                try:
                    ot_date = datetime.strptime(extracted.get("date"), "%Y-%m-%d").date()
                    hours = float(extracted.get("hours", 0))
                    reason = extracted.get("notes", extracted.get("reason", ""))
                    
                    ot_request = create_ot_request(
                        employee_id=state["employee_id"],
                        ot_date=ot_date,
                        hours=hours,
                        reason=reason
                    )
                    
                    state["request_id"] = ot_request.request_id
                    state["response"] = f"✅ Your overtime request has been submitted for approval.\n\n**Request ID:** {ot_request.request_id}\n**Date:** {ot_date}\n**Hours:** {hours}\n**Status:** Pending manager approval\n\nYou'll receive a notification once it's reviewed."
                    state["is_complete"] = True
                    
                    audit_service.log_event(
                        event_type="OT_REQUEST_CREATED",
                        session_id=state["session_id"],
                        employee_id=state["employee_id"],
                        details={"request_id": ot_request.request_id, "hours": hours}
                    )
                except Exception as e:
                    state["response"] = f"I encountered an issue creating your OT request: {str(e)}. Please contact your manager directly."
                
                state["current_step"] = "ot_request_submitted"
            
            return state
        
        # Handle RO Swap Request
        elif intent == "ro_swap_request":
            from ..models.employee import create_ro_request
            from datetime import datetime
            
            extracted = state.get("extracted_data", {})
            missing = state.get("missing_fields", [])
            
            if missing:
                # Need more info
                if "original_date" in missing:
                    state["response"] = "I can help you swap your regular off day. What is your current scheduled RO date?"
                elif "new_date" in missing:
                    state["response"] = "What date would you like to swap to?"
                elif "reason" in missing:
                    state["response"] = "Please provide a reason for this swap request."
                state["current_step"] = "collect_ro_info"
            else:
                # Create RO swap request
                try:
                    original_date = datetime.strptime(extracted.get("original_date"), "%Y-%m-%d").date()
                    new_date = datetime.strptime(extracted.get("new_date"), "%Y-%m-%d").date()
                    reason = extracted.get("notes", extracted.get("reason", ""))
                    
                    ro_request = create_ro_request(
                        employee_id=state["employee_id"],
                        original_ro_date=original_date,
                        requested_ro_date=new_date,
                        reason=reason
                    )
                    
                    state["request_id"] = ro_request.request_id
                    state["response"] = f"✅ Your RO swap request has been submitted for approval.\n\n**Request ID:** {ro_request.request_id}\n**Original RO:** {original_date}\n**Requested RO:** {new_date}\n**Status:** Pending approval\n\nYou'll receive a notification once it's reviewed."
                    state["is_complete"] = True
                    
                    audit_service.log_event(
                        event_type="RO_SWAP_REQUESTED",
                        session_id=state["session_id"],
                        employee_id=state["employee_id"],
                        details={"request_id": ro_request.request_id}
                    )
                except Exception as e:
                    state["response"] = f"I encountered an issue creating your RO swap request: {str(e)}. Please contact crew scheduling."
                
                state["current_step"] = "ro_swap_submitted"
            
            return state
        
        # Handle Training Query
        elif intent == "training_query":
            from ..models.employee import get_training_records
            
            training_records = get_training_records(state["employee_id"])
            
            if training_records:
                upcoming = [tr for tr in training_records if tr.status == "upcoming"]
                overdue = [tr for tr in training_records if tr.status == "overdue"]
                completed = [tr for tr in training_records if tr.status == "completed"]
                
                response_parts = ["## Your Training Status\n"]
                
                if overdue:
                    response_parts.append("### ⚠️ OVERDUE Training")
                    for tr in overdue:
                        response_parts.append(f"- **{tr.training_name}** - Due: {tr.expiry_date}")
                    response_parts.append("")
                
                if upcoming:
                    response_parts.append("### 📅 Upcoming Training")
                    for tr in upcoming:
                        response_parts.append(f"- **{tr.training_name}** - Expires: {tr.expiry_date}")
                    response_parts.append("")
                
                if completed:
                    response_parts.append("### ✅ Completed Training")
                    for tr in completed[:3]:  # Show last 3
                        response_parts.append(f"- **{tr.training_name}** - Valid until: {tr.expiry_date}")
                    response_parts.append("")
                
                response_parts.append("To register for training, visit the Learning Portal at learning.aircanada.ca or contact Learning & Development at learning@aircanada.ca.")
                
                state["response"] = "\n".join(response_parts)
            else:
                state["response"] = "I don't have training records on file for you. Please contact Learning & Development at learning@aircanada.ca or visit learning.aircanada.ca for your training status."
            
            state["current_step"] = "training_info_provided"
            
            audit_service.log_chat_message(
                session_id=state["session_id"],
                employee_id=state["employee_id"],
                message=state["response"],
                role="assistant"
            )
            
            return state
        
        # New: Handle general questions
        elif intent in ["leave_inquiry", "benefits_question", "payroll_question", "travel_benefits", "policy_question", "contact_inquiry", "general_question", "greeting"]:
            # Use Gemini to answer the question
            answer = await gemini_client.answer_question(
                question=state["current_message"],
                conversation_history=[
                    {"role": m.get("role"), "content": m.get("content")}
                    for m in state.get("messages", [])
                ],
                language=state["language"],
                employee_id=state["employee_id"]
            )
            state["response"] = answer
            state["current_step"] = "answer_question"
            
            # Log response
            audit_service.log_chat_message(
                session_id=state["session_id"],
                employee_id=state["employee_id"],
                message=answer,
                role="assistant"
            )
            return state
        
        # Generate response normal flow
        state = await self._generate_response(state)
        
        return state
    
    async def start_session(
        self,
        employee_id: str,
        language: str = "EN"
    ) -> Dict[str, Any]:
        """Start a new chat session"""
        session_id = f"SES-{uuid.uuid4().hex[:8].upper()}"
        
        # Create initial state
        state = {
            "session_id": session_id,
            "employee_id": employee_id,
            "language": language,
            "messages": [],
            "current_message": "",
            "response": "",
            "intent": None,
            "intent_confidence": 0.0,
            "extracted_data": {},
            "missing_fields": [],
            "absence_date": None,
            "absence_reason": None,
            "shift_id": None,
            "notes": None,
            "policy_result": None,
            "decision": None,
            "confidence_score": 0.0,
            "escalation_reason": None,
            "request_id": None,
            "hris_record_id": None,
            "current_step": "start",
            "workflow_history": ["start"],
            "is_complete": False,
            "requires_confirmation": False,
            "error": None
        }
        
        self.sessions[session_id] = state
        
        # Log session start
        audit_service.log_chat_started(
            session_id=session_id,
            employee_id=employee_id,
            language=language
        )
        
        # Generate welcome message
        if language == "FR":
            welcome = "Bonjour! Je suis l'assistant RH virtuel d'Air Canada. Je peux vous aider à signaler une absence. Comment puis-je vous aider aujourd'hui?"
        else:
            welcome = "Hello! I'm Air Canada's virtual HR assistant. I can help you report an absence. How may I assist you today?"
        
        return {
            "session_id": session_id,
            "welcome_message": welcome,
            "language": language
        }
    
    async def process_message(
        self,
        session_id: str,
        message: str,
        language: str = None
    ) -> Dict[str, Any]:
        """Process a user message through the workflow"""
        if session_id not in self.sessions:
            return {
                "error": "Session not found",
                "session_id": session_id
            }
        
        state = self.sessions[session_id]
        
        # Add user message to conversation
        state["messages"].append({
            "role": "user",
            "content": message
        })
        state["current_message"] = message
        
        if language:
            state["language"] = language
        
        # Log user message
        audit_service.log_chat_message(
            session_id=session_id,
            employee_id=state["employee_id"],
            message=message,
            role="user"
        )
        
        # Run workflow
        try:
            result = await self._run_workflow(state)
            self.sessions[session_id] = result
            
            # Add assistant response to messages
            if result.get("response"):
                result["messages"].append({
                    "role": "assistant",
                    "content": result["response"]
                })
            
            return {
                "session_id": session_id,
                "response": result.get("response", ""),
                "requires_confirmation": result.get("requires_confirmation", False),
                "confirmation_data": result.get("extracted_data") if result.get("requires_confirmation") else None,
                "escalated": result.get("decision") == "escalate",
                "is_complete": result.get("is_complete", False),
                "workflow_step": result.get("current_step"),
                "request_id": result.get("request_id")
            }
        except Exception as e:
            print(f"Workflow error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "session_id": session_id,
                "response": "I apologize, but I encountered an issue processing your request. Please try again or contact HR directly.",
                "error": str(e)
            }
    
    def get_session_state(self, session_id: str) -> Dict[str, Any]:
        """Get current session state for workflow visualization"""
        if session_id not in self.sessions:
            return {"error": "Session not found"}
        
        state = self.sessions[session_id]
        
        return {
            "session_id": session_id,
            "current_step": state.get("current_step"),
            "workflow_history": state.get("workflow_history", []),
            "is_complete": state.get("is_complete", False),
            "decision": state.get("decision"),
            "extracted_data": state.get("extracted_data"),
            "policy_result": state.get("policy_result")
        }


# Singleton instance
workflow_orchestrator = HRWorkflowOrchestrator()
