"""
Mock HRIS (Human Resource Information System) Service
Simulates integration with Air Canada's HR systems
"""
from datetime import date, datetime
from typing import Optional, Dict, List, Any
import uuid


class MockHRISService:
    """Mock HRIS service for the POC"""
    
    def __init__(self):
        self._absence_records: Dict[str, Dict] = {}
        self._notifications: List[Dict] = []
    
    def record_absence(
        self,
        employee_id: str,
        absence_date: date,
        reason: str,
        shift_id: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Record an absence in the HRIS system
        Returns confirmation details
        """
        record_id = f"HRIS-{uuid.uuid4().hex[:8].upper()}"
        
        record = {
            "record_id": record_id,
            "employee_id": employee_id,
            "absence_date": absence_date.isoformat(),
            "reason": reason,
            "shift_id": shift_id,
            "notes": notes,
            "recorded_at": datetime.now().isoformat(),
            "status": "recorded",
            "payroll_impact": self._calculate_payroll_impact(reason),
            "coverage_requested": shift_id is not None
        }
        
        self._absence_records[record_id] = record
        
        # Simulate notification to manager
        self._send_manager_notification(employee_id, absence_date, reason)
        
        return record
    
    def _calculate_payroll_impact(self, reason: str) -> Dict[str, Any]:
        """Calculate payroll impact based on absence reason"""
        paid_reasons = ["sick", "bereavement", "family_emergency"]
        is_paid = reason.lower() in paid_reasons
        
        return {
            "is_paid": is_paid,
            "leave_type": "paid" if is_paid else "unpaid",
            "hours_deducted": 0 if is_paid else 8,
            "benefit_days_used": 1 if is_paid else 0
        }
    
    def _send_manager_notification(
        self,
        employee_id: str,
        absence_date: date,
        reason: str
    ) -> None:
        """Send notification to employee's manager"""
        notification = {
            "notification_id": f"NOT-{uuid.uuid4().hex[:6].upper()}",
            "type": "manager_alert",
            "employee_id": employee_id,
            "message": f"Employee {employee_id} has reported absence for {absence_date}: {reason}",
            "sent_at": datetime.now().isoformat(),
            "status": "sent"
        }
        self._notifications.append(notification)
    
    def get_employee_schedule(
        self,
        employee_id: str,
        target_date: date
    ) -> Optional[Dict[str, Any]]:
        """Get employee's schedule for a specific date"""
        # Mock schedule data
        mock_schedules = {
            "AC12345": {
                "shift_id": "SH-001",
                "start_time": "06:00",
                "end_time": "14:00",
                "position": "Flight Attendant",
                "flights": ["AC101", "AC102"],
                "base": "YYZ"
            },
            "AC12346": {
                "shift_id": "SH-002",
                "start_time": "05:00",
                "end_time": "17:00",
                "position": "Pilot",
                "flights": ["AC301"],
                "base": "YUL"
            }
        }
        
        if employee_id in mock_schedules:
            schedule = mock_schedules[employee_id].copy()
            schedule["date"] = target_date.isoformat()
            schedule["employee_id"] = employee_id
            return schedule
        
        return None
    
    def check_sick_leave_balance(self, employee_id: str) -> Dict[str, Any]:
        """Check employee's sick leave balance"""
        # Mock balance data
        mock_balances = {
            "AC12345": {"total": 10, "used": 2, "remaining": 8},
            "AC12346": {"total": 10, "used": 5, "remaining": 5},
            "AC12347": {"total": 10, "used": 9, "remaining": 1},
            "AC12348": {"total": 10, "used": 0, "remaining": 10},
        }
        
        return mock_balances.get(
            employee_id,
            {"total": 10, "used": 0, "remaining": 10}
        )
    
    def request_coverage(
        self,
        employee_id: str,
        shift_id: str,
        absence_date: date
    ) -> Dict[str, Any]:
        """Request coverage for a shift"""
        return {
            "coverage_request_id": f"COV-{uuid.uuid4().hex[:6].upper()}",
            "shift_id": shift_id,
            "employee_id": employee_id,
            "date": absence_date.isoformat(),
            "status": "pending_coverage",
            "message": "Coverage request has been sent to available crew members"
        }
    
    def get_absence_history(
        self,
        employee_id: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get recent absence history for an employee"""
        # Return recorded absences for this employee
        return [
            record for record in self._absence_records.values()
            if record["employee_id"] == employee_id
        ]


# Singleton instance
hris_service = MockHRISService()
