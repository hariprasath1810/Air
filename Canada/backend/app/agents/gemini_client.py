"""
Gemini AI Client
Handles all interactions with the Gemini API for the HR assistant
"""
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from ..config import settings
from ..data.knowledge_base import get_knowledge_base_context, get_employee_context


class GeminiClient:
    """Client for interacting with the Gemini API"""
    
    def __init__(self):
        self.model = None
        self.is_configured = False
        self._configure()
    
    def get_debug_info(self) -> str:
        """Get debug information about the client"""
        key_status = "Present" if settings.google_api_key else "Missing"
        if settings.google_api_key:
            key_preview = f"{settings.google_api_key[:4]}..."
        else:
            key_preview = "N/A"
            
        return f"""
Gemini Client Debug Info:
- Configured: {self.is_configured}
- GENAI Available: {GENAI_AVAILABLE}
- API Key Status: {key_status}
- API Key Prefix: {key_preview}
- Model: {self.model.model_name.split('/')[-1] if self.model else 'None'}
- Settings Model: {settings.gemini_model}
"""

    def _configure(self):
        """Configure the Gemini client"""
        print(f"DEBUG: Configuring Gemini Client...")
        print(f"DEBUG: GENAI_AVAILABLE = {GENAI_AVAILABLE}")
        print(f"DEBUG: API Key present? = {bool(settings.google_api_key)}")
        if settings.google_api_key:
            print(f"DEBUG: API Key start: {settings.google_api_key[:5]}...")
        
        if not GENAI_AVAILABLE:
            print("Google Generative AI package not installed. Running in demo mode.")
            return
        
        if settings.google_api_key:
            try:
                print(f"DEBUG: Attempting to configure with model {settings.gemini_model}")
                genai.configure(api_key=settings.google_api_key)
                self.model = genai.GenerativeModel(settings.gemini_model)
                self.is_configured = True
                print(f"✅ Gemini client configured successfully with model: {settings.gemini_model}")
            except Exception as e:
                print(f"❌ Failed to configure Gemini: {e}")
                import traceback
                traceback.print_exc()
                print("Running in demo mode.")
        else:
            print("No Google API key found. Running in demo mode.")
    
    def _get_system_prompt(self, language: str = "EN") -> str:
        """Get the system prompt with knowledge base context"""
        
        lang_instruction = "Respond in English." if language == "EN" else "Répondez en français."
        
        knowledge_context = get_knowledge_base_context()
        
        return f"""You are an AI HR Assistant for Air Canada. You help employees with HR-related questions and tasks.

## YOUR ROLE
- Answer questions about HR policies, benefits, payroll, leave, and company information
- Help employees report absences (sick leave, personal days, vacation, etc.)
- Provide information about travel benefits, health insurance, retirement plans
- Guide employees to the right resources and contacts
- Be professional, helpful, and empathetic

## LANGUAGE INSTRUCTION
{lang_instruction}

## KNOWLEDGE BASE
{knowledge_context}

## IMPORTANT GUIDELINES
1. Always be professional and courteous
2. If you don't know something, say so and direct them to HR at hr.support@aircanada.ca or 1-888-247-2262
3. For absence reporting, collect: date, reason, and any notes
4. For sensitive matters (termination, harassment, legal issues), refer to Employee Relations or HR
5. Be empathetic when employees are sick or dealing with emergencies
6. Provide specific information from the knowledge base when answering questions
7. If asked about specific employee data (leave balances, etc.), use the provided employee context
8. Format responses clearly with bullet points when listing multiple items
9. Keep responses concise but complete
10. For travel benefits, remind employees about standby policies

## CURRENT DATE
Today is {datetime.now().strftime('%B %d, %Y')} ({datetime.now().strftime('%A')})

## ABSENCE REPORTING FLOW
When an employee wants to report an absence:
1. Ask for the reason (sick, personal, vacation, family emergency, bereavement)
2. Confirm the date(s)
3. Ask for any additional notes if relevant
4. Confirm all details before processing
5. Let them know their manager will be notified
"""
    
    async def detect_intent_and_extract(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        language: str = "EN",
        employee_id: str = None
    ) -> Dict[str, Any]:
        """
        Detect intent and extract relevant information from user message
        """
        if not self.is_configured:
            return self._mock_intent_detection(message, language)
        
        try:
            # Build employee context if available
            employee_context = ""
            if employee_id:
                try:
                    employee_context = get_employee_context(employee_id)
                except:
                    pass
            
            prompt = f"""Analyze this HR assistant conversation and extract information.

{employee_context}

CONVERSATION:
{self._format_conversation(conversation_history)}

LATEST MESSAGE: "{message}"

Respond with a JSON object containing:
{{
    "intent": "one of: absence_report, leave_inquiry, benefits_question, payroll_question, travel_benefits, policy_question, contact_inquiry, general_question, confirmation, greeting, overtime_request, ro_swap_request, training_query, unknown",
    "confidence": 0.0 to 1.0,
    "extracted": {{
        "date": "YYYY-MM-DD if mentioned",
        "reason": "sick/personal/vacation/family_emergency/bereavement/overtime/ro_swap/other if mentioned",
        "hours": "number of OT hours if OT request",
        "original_date": "YYYY-MM-DD for RO swap original date",
        "new_date": "YYYY-MM-DD for RO swap requested date",
        "notes": "any additional context provided"
    }},
    "missing_fields": ["list of required fields still needed"],
    "summary": "brief summary of what the user wants"
}}

Only return valid JSON, no other text."""

            response = self.model.generate_content(prompt)
            
            # Parse the JSON response
            response_text = response.text.strip()
            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            
            result = json.loads(response_text)
            return result
            
        except Exception as e:
            print(f"Intent detection error: {e}")
            return self._mock_intent_detection(message, language)
    
    async def generate_response(
        self,
        state: Dict[str, Any],
        language: str = "EN"
    ) -> str:
        """
        Generate a conversational response based on current state
        """
        if not self.is_configured:
            return self._mock_response(state, language)
        
        try:
            # Build employee context
            employee_context = ""
            employee_id = state.get("employee_id")
            if employee_id:
                try:
                    employee_context = get_employee_context(employee_id)
                except:
                    pass
            
            system_prompt = self._get_system_prompt(language)
            
            # Build context about current state
            state_context = f"""
## CURRENT CONVERSATION STATE
- Intent: {state.get('intent', 'unknown')}
- Current Step: {state.get('current_step', 'unknown')}
- Decision: {state.get('decision', 'pending')}
- Is Complete: {state.get('is_complete', False)}
- Requires Confirmation: {state.get('requires_confirmation', False)}
- Escalation Reason: {state.get('escalation_reason', 'N/A')}

## EXTRACTED DATA
{json.dumps(state.get('extracted_data', {}), indent=2)}

## EMPLOYEE CONTEXT
{employee_context}
"""
            
            # Build conversation history
            conversation = self._format_conversation(state.get('messages', []))
            
            # Build the prompt
            prompt = f"""{system_prompt}

{state_context}

## CONVERSATION SO FAR
{conversation}

Based on the current state and conversation, generate an appropriate response. 

If the request was processed successfully (is_complete=True, decision=approve), confirm the approval warmly.
If escalated (decision=escalate), explain that the request needs human review.
If more information is needed, ask for specific missing details.
If answering a question, provide helpful and accurate information from the knowledge base.

Keep the response conversational, professional, and concise."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Response generation error: {e}")
            return self._mock_response(state, language)
    
    async def answer_question(
        self,
        question: str,
        conversation_history: List[Dict[str, str]],
        language: str = "EN",
        employee_id: str = None
    ) -> str:
        """
        Answer a general HR question using the knowledge base
        """
        if not self.is_configured:
            return self._mock_question_answer(question, language)
        
        try:
            # Build employee context
            employee_context = ""
            if employee_id:
                try:
                    employee_context = get_employee_context(employee_id)
                except:
                    pass
            
            system_prompt = self._get_system_prompt(language)
            
            prompt = f"""{system_prompt}

## EMPLOYEE CONTEXT
{employee_context}

## CONVERSATION HISTORY
{self._format_conversation(conversation_history)}

## QUESTION
{question}

Please provide a helpful, accurate, and concise answer based on the Air Canada HR knowledge base. 
If the question is about something not covered in the knowledge base, acknowledge that and direct them to the appropriate contact."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Question answering error: {e}")
            return self._mock_question_answer(question, language, error=str(e))
    
    def _format_conversation(self, messages: List[Dict[str, str]]) -> str:
        """Format conversation history for prompts"""
        if not messages:
            return "No previous messages."
        
        formatted = []
        for msg in messages[-10:]:  # Last 10 messages
            role = msg.get("role", "unknown").upper()
            content = msg.get("content", "")
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)
    
    def _mock_intent_detection(self, message: str, language: str) -> Dict[str, Any]:
        """Mock intent detection for demo mode"""
        message_lower = message.lower()
        
        # Detect intent based on keywords
        if any(word in message_lower for word in ["sick", "ill", "unwell", "malade", "cannot come", "can't come", "won't be able"]):
            return {
                "intent": "absence_report",
                "confidence": 0.9,
                "extracted": {"reason": "sick", "date": datetime.now().strftime("%Y-%m-%d")},
                "missing_fields": [],
                "summary": "Employee reporting sick leave"
            }
        elif any(word in message_lower for word in ["vacation", "vacances", "holiday", "time off", "leave balance"]):
            return {
                "intent": "leave_inquiry",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee asking about vacation/leave"
            }
        elif any(word in message_lower for word in ["travel", "flight", "standby", "pass", "voyage"]):
            return {
                "intent": "travel_benefits",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee asking about travel benefits"
            }
        elif any(word in message_lower for word in ["pay", "salary", "payroll", "paycheck", "paie"]):
            return {
                "intent": "payroll_question",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee asking about payroll"
            }
        elif any(word in message_lower for word in ["benefit", "insurance", "health", "dental", "vision", "pension"]):
            return {
                "intent": "benefits_question",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee asking about benefits"
            }
        elif any(word in message_lower for word in ["yes", "correct", "confirm", "oui", "right"]):
            return {
                "intent": "confirmation",
                "confidence": 0.95,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee confirming"
            }
        elif any(word in message_lower for word in ["hello", "hi", "hey", "bonjour", "salut"]):
            return {
                "intent": "greeting",
                "confidence": 0.95,
                "extracted": {},
                "missing_fields": [],
                "summary": "Greeting"
            }
        elif any(word in message_lower for word in ["overtime", "ot", "extra hours", "work extra"]):
            return {
                "intent": "overtime_request",
                "confidence": 0.9,
                "extracted": {},
                "missing_fields": ["date", "hours", "reason"],
                "summary": "Employee requesting overtime"
            }
        elif any(word in message_lower for word in ["swap", "ro", "regular off", "day off", "change schedule"]):
            return {
                "intent": "ro_swap_request",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": ["original_date", "new_date", "reason"],
                "summary": "Employee requesting RO swap"
            }
        elif any(word in message_lower for word in ["training", "course", "certification", "learning", "formation"]):
            return {
                "intent": "training_query",
                "confidence": 0.85,
                "extracted": {},
                "missing_fields": [],
                "summary": "Employee asking about training"
            }
        else:
            return {
                "intent": "general_question",
                "confidence": 0.6,
                "extracted": {},
                "missing_fields": [],
                "summary": "General inquiry"
            }
    
    def _mock_response(self, state: Dict[str, Any], language: str) -> str:
        """Mock response generation for demo mode"""
        intent = state.get("intent", "unknown")
        decision = state.get("decision")
        is_complete = state.get("is_complete", False)
        
        if language == "FR":
            if is_complete and decision == "approve":
                return "Votre demande de congé maladie a été approuvée et enregistrée. Votre gestionnaire a été notifié automatiquement. Prenez soin de vous et bon rétablissement!"
            elif decision == "escalate":
                return "Votre demande a été transmise à un conseiller RH pour examen. Vous recevrez une réponse sous peu."
            elif intent == "absence_report":
                return "Je comprends. Je vais traiter votre demande de congé maladie pour aujourd'hui. Est-ce correct?"
            else:
                return "Je peux vous aider avec les questions RH. Que souhaitez-vous savoir?"
        else:
            if is_complete and decision == "approve":
                return "Your sick leave request has been approved and recorded. Your manager has been automatically notified. Take care and get well soon!"
            elif decision == "escalate":
                return "Your request has been forwarded to an HR advisor for review. You'll receive a response shortly."
            elif intent == "absence_report":
                return "I understand. I'll process your sick leave request for today. Is this correct?"
            else:
                return "I can help you with HR-related questions. What would you like to know?"
    
    def _mock_question_answer(self, question: str, language: str, error: str = None) -> str:
        """Mock question answering for demo mode"""
        question_lower = question.lower()
        
        if "vacation" in question_lower or "how many days" in question_lower:
            if language == "FR":
                return "Les congés annuels dépendent de l'ancienneté: 0-4 ans = 15 jours, 5-9 ans = 20 jours, 10-14 ans = 25 jours, 15+ ans = 30 jours. Jusqu'à 5 jours peuvent être reportés à l'année suivante."
            return "Vacation entitlement depends on tenure: 0-4 years = 15 days (3 weeks), 5-9 years = 20 days, 10-14 years = 25 days, 15+ years = 30 days. Up to 5 days can carry over to the next year."
        
        elif "travel" in question_lower or "flight" in question_lower:
            if language == "FR":
                return "En tant qu'employé d'Air Canada, vous bénéficiez de voyages standby illimités, 6 laissez-passer compagnon par an, et des réductions sur les hôtels partenaires et les locations de voiture. Visitez travelbenefits.aircanada.ca pour réserver."
            return "As an Air Canada employee, you get unlimited standby travel on Air Canada flights, 6 companion passes per year, and discounts on partner hotels and car rentals. Visit travelbenefits.aircanada.ca to book."
        
        elif "pay" in question_lower or "when" in question_lower:
            if language == "FR":
                return "Air Canada paie les employés aux deux semaines, le vendredi. Les bulletins de paie sont disponibles sur le portail MyHR."
            return "Air Canada pays employees bi-weekly on Fridays. Pay stubs are available on the MyHR portal."
        
        else:
            if language == "FR":
                error_msg = f" (Erreur: {error})" if error else ""
                return f"Je suis désolé, je n'ai pas d'information spécifique à ce sujet.{error_msg} Veuillez contacter les RH à hr.support@aircanada.ca ou appelez le 1-888-247-2262."
            error_msg = f" (Error: {error})" if error else ""
            return f"I don't have specific information on that.{error_msg} Please contact HR at hr.support@aircanada.ca or call 1-888-247-2262 for assistance."


# Singleton instance
gemini_client = GeminiClient()
