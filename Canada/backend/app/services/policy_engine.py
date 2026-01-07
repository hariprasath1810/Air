"""
Policy Validation Engine
Validates absence requests against Air Canada HR policies
"""
from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum


class PolicyResult(str, Enum):
    APPROVED = "approved"
    NEEDS_REVIEW = "needs_review"
    ESCALATE = "escalate"
    REJECTED = "rejected"


class PolicyValidationResult:
    """Result of policy validation"""
    
    def __init__(
        self,
        result: PolicyResult,
        confidence: float,
        reasons: List[str],
        escalation_reason: Optional[str] = None,
        recommendation: Optional[str] = None
    ):
        self.result = result
        self.confidence = confidence
        self.reasons = reasons
        self.escalation_reason = escalation_reason
        self.recommendation = recommendation
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "result": self.result.value,
            "confidence": self.confidence,
            "reasons": self.reasons,
            "escalation_reason": self.escalation_reason,
            "recommendation": self.recommendation
        }


class PolicyValidationEngine:
    """
    Policy validation engine for HR requests
    Implements Air Canada's absence policies
    """
    
    # Policy thresholds
    MAX_CONSECUTIVE_SICK_DAYS = 3  # Before requiring doctor's note
    MIN_NOTICE_HOURS = 2  # Minimum hours before shift
    MAX_MONTHLY_ABSENCES = 3  # Maximum absences per month
    CRITICAL_COVERAGE_POSITIONS = ["Pilot", "Flight Attendant"]
    
    def validate_absence_request(
        self,
        employee_id: str,
        absence_date: date,
        reason: str,
        shift_start_time: Optional[str] = None,
        absence_history: Optional[List[Dict]] = None,
        leave_balance: Optional[Dict] = None,
        position: Optional[str] = None
    ) -> PolicyValidationResult:
        """
        Validate an absence request against all policies
        Returns approval decision with confidence score
        """
        validations = []
        escalation_reasons = []
        confidence = 1.0
        
        # 1. Validate notice period
        notice_result = self._validate_notice_period(
            absence_date,
            shift_start_time
        )
        validations.append(notice_result)
        if not notice_result["passed"]:
            confidence *= 0.7
            escalation_reasons.append(notice_result["reason"])
        
        # 2. Validate leave balance
        if leave_balance:
            balance_result = self._validate_leave_balance(
                leave_balance,
                reason
            )
            validations.append(balance_result)
            if not balance_result["passed"]:
                confidence *= 0.5
                escalation_reasons.append(balance_result["reason"])
        
        # 3. Check absence frequency
        if absence_history:
            frequency_result = self._validate_absence_frequency(
                absence_history,
                absence_date
            )
            validations.append(frequency_result)
            if not frequency_result["passed"]:
                confidence *= 0.6
                escalation_reasons.append(frequency_result["reason"])
        
        # 4. Check consecutive sick days
        if reason.lower() == "sick" and absence_history:
            consecutive_result = self._validate_consecutive_sick_days(
                absence_history,
                absence_date
            )
            validations.append(consecutive_result)
            if not consecutive_result["passed"]:
                confidence *= 0.4
                escalation_reasons.append(consecutive_result["reason"])
        
        # 5. Critical position check
        if position in self.CRITICAL_COVERAGE_POSITIONS:
            coverage_result = self._validate_critical_coverage(
                position,
                absence_date
            )
            validations.append(coverage_result)
            if not coverage_result["passed"]:
                confidence *= 0.8
                # Critical positions still auto-approve but flag for coverage
        
        # Determine final decision
        all_passed = all(v["passed"] for v in validations)
        
        if all_passed and confidence >= 0.8:
            return PolicyValidationResult(
                result=PolicyResult.APPROVED,
                confidence=confidence,
                reasons=[f"✓ {v['reason']}" for v in validations if v["passed"]],
                recommendation="Auto-approve: All policies satisfied"
            )
        elif confidence >= 0.5:
            return PolicyValidationResult(
                result=PolicyResult.NEEDS_REVIEW,
                confidence=confidence,
                reasons=[v["reason"] for v in validations],
                escalation_reason="; ".join(escalation_reasons) if escalation_reasons else None,
                recommendation="Recommend approval with review"
            )
        else:
            return PolicyValidationResult(
                result=PolicyResult.ESCALATE,
                confidence=confidence,
                reasons=[v["reason"] for v in validations],
                escalation_reason="; ".join(escalation_reasons),
                recommendation="Escalate to human advisor for review"
            )
    
    def _validate_notice_period(
        self,
        absence_date: date,
        shift_start_time: Optional[str]
    ) -> Dict[str, Any]:
        """Check if adequate notice was provided"""
        now = datetime.now()
        absence_datetime = datetime.combine(absence_date, datetime.min.time())
        
        if shift_start_time:
            hours, minutes = map(int, shift_start_time.split(":"))
            absence_datetime = absence_datetime.replace(hour=hours, minute=minutes)
        
        hours_notice = (absence_datetime - now).total_seconds() / 3600
        
        if hours_notice < 0:
            return {
                "passed": True,
                "reason": "Same-day absence notification (after shift start)",
                "policy": "notice_period"
            }
        elif hours_notice >= self.MIN_NOTICE_HOURS:
            return {
                "passed": True,
                "reason": f"Adequate notice provided ({hours_notice:.1f} hours)",
                "policy": "notice_period"
            }
        else:
            return {
                "passed": False,
                "reason": f"Short notice ({hours_notice:.1f} hours, minimum {self.MIN_NOTICE_HOURS} required)",
                "policy": "notice_period"
            }
    
    def _validate_leave_balance(
        self,
        leave_balance: Dict,
        reason: str
    ) -> Dict[str, Any]:
        """Check if employee has sufficient leave balance"""
        remaining = leave_balance.get("remaining", 0)
        
        if reason.lower() in ["sick", "bereavement", "family_emergency"]:
            if remaining > 0:
                return {
                    "passed": True,
                    "reason": f"Leave balance available ({remaining} days remaining)",
                    "policy": "leave_balance"
                }
            else:
                return {
                    "passed": False,
                    "reason": "No paid leave balance remaining",
                    "policy": "leave_balance"
                }
        else:
            return {
                "passed": True,
                "reason": "Leave type does not require balance check",
                "policy": "leave_balance"
            }
    
    def _validate_absence_frequency(
        self,
        absence_history: List[Dict],
        absence_date: date
    ) -> Dict[str, Any]:
        """Check absence frequency in the current month"""
        current_month = absence_date.month
        current_year = absence_date.year
        
        monthly_absences = sum(
            1 for absence in absence_history
            if (isinstance(absence.get("absence_date"), str) and
                absence.get("absence_date", "")[:7] == f"{current_year}-{current_month:02d}")
        )
        
        if monthly_absences < self.MAX_MONTHLY_ABSENCES:
            return {
                "passed": True,
                "reason": f"Absence frequency acceptable ({monthly_absences} this month)",
                "policy": "frequency"
            }
        else:
            return {
                "passed": False,
                "reason": f"High absence frequency ({monthly_absences} absences this month)",
                "policy": "frequency"
            }
    
    def _validate_consecutive_sick_days(
        self,
        absence_history: List[Dict],
        absence_date: date
    ) -> Dict[str, Any]:
        """Check for consecutive sick days"""
        sick_absences = [
            a for a in absence_history
            if a.get("reason", "").lower() == "sick"
        ]
        
        # Count consecutive days before this absence
        consecutive = 0
        check_date = absence_date - timedelta(days=1)
        
        for _ in range(self.MAX_CONSECUTIVE_SICK_DAYS + 1):
            if any(
                a.get("absence_date") == check_date.isoformat()
                for a in sick_absences
            ):
                consecutive += 1
                check_date -= timedelta(days=1)
            else:
                break
        
        if consecutive < self.MAX_CONSECUTIVE_SICK_DAYS:
            return {
                "passed": True,
                "reason": f"Consecutive sick days within limit ({consecutive} previous days)",
                "policy": "consecutive_sick"
            }
        else:
            return {
                "passed": False,
                "reason": f"Extended sick absence ({consecutive}+ days) - doctor's note may be required",
                "policy": "consecutive_sick"
            }
    
    def _validate_critical_coverage(
        self,
        position: str,
        absence_date: date
    ) -> Dict[str, Any]:
        """Check if position requires critical coverage"""
        return {
            "passed": True,  # Still approve but flag
            "reason": f"Critical position ({position}) - coverage notification sent",
            "policy": "critical_coverage",
            "requires_coverage": True
        }


# Singleton instance
policy_engine = PolicyValidationEngine()
