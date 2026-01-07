"""
Employee data models and mock database
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class Employee(BaseModel):
    """Employee model representing an Air Canada employee"""
    employee_id: str
    first_name: str
    last_name: str
    email: str
    department: str
    position: str
    hire_date: date
    shift_pattern: str
    language_preference: str = "EN"
    manager_id: Optional[str] = None
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


class LeaveBalance(BaseModel):
    """Leave balance for an employee"""
    employee_id: str
    sick_days_remaining: int = 10
    vacation_days_remaining: int = 15
    personal_days_remaining: int = 3


class TrainingRecord(BaseModel):
    """Training record for an employee"""
    training_id: str
    employee_id: str
    training_name: str
    category: str  # "mandatory_annual", "biennial", "crew_specific", "certification"
    completion_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: str  # "completed", "overdue", "upcoming"
    reminder_sent: bool = False


class OTRequest(BaseModel):
    """Overtime request"""
    request_id: str
    employee_id: str
    request_date: date
    ot_date: date
    hours: float
    reason: str
    status: str  # "pending", "approved", "rejected"
    approver_id: Optional[str] = None


class ROSwapRequest(BaseModel):
    """Regular Off swap request"""
    request_id: str
    employee_id: str
    request_date: date
    original_ro_date: date
    requested_ro_date: date
    reason: str
    swap_with_employee_id: Optional[str] = None
    status: str  # "pending", "approved", "rejected"
    approver_id: Optional[str] = None


class Shift(BaseModel):
    """Shift model for crew scheduling"""
    shift_id: str
    employee_id: str
    date: date
    start_time: str
    end_time: str
    flight_numbers: List[str] = []
    status: str = "scheduled"


# Mock Employee Database
MOCK_EMPLOYEES = {
    "AC12345": Employee(
        employee_id="AC12345",
        first_name="Sarah",
        last_name="Chen",
        email="sarah.chen@aircanada.ca",
        department="Flight Operations",
        position="Flight Attendant",
        hire_date=date(2019, 3, 15),
        shift_pattern="4-on-2-off",
        language_preference="EN",
        manager_id="AC00123"
    ),
    "AC12346": Employee(
        employee_id="AC12346",
        first_name="Jean-Pierre",
        last_name="Dubois",
        email="jp.dubois@aircanada.ca",
        department="Flight Operations",
        position="Pilot",
        hire_date=date(2015, 8, 22),
        shift_pattern="Variable",
        language_preference="FR",
        manager_id="AC00124"
    ),
    "AC12347": Employee(
        employee_id="AC12347",
        first_name="Michael",
        last_name="Thompson",
        email="m.thompson@aircanada.ca",
        department="Ground Operations",
        position="Ramp Agent",
        hire_date=date(2021, 1, 10),
        shift_pattern="Rotating",
        language_preference="EN",
        manager_id="AC00125"
    ),
    "AC12348": Employee(
        employee_id="AC12348",
        first_name="Marie",
        last_name="Tremblay",
        email="m.tremblay@aircanada.ca",
        department="Customer Service",
        position="Gate Agent",
        hire_date=date(2020, 6, 5),
        shift_pattern="Fixed",
        language_preference="FR",
        manager_id="AC00126"
    ),
}


# Mock Shifts Database
MOCK_SHIFTS = {
    "AC12345": [
        Shift(
            shift_id="SH001",
            employee_id="AC12345",
            date=date(2026, 1, 5),
            start_time="06:00",
            end_time="14:00",
            flight_numbers=["AC101", "AC102"],
            status="scheduled"
        ),
        Shift(
            shift_id="SH002",
            employee_id="AC12345",
            date=date(2026, 1, 6),
            start_time="08:00",
            end_time="16:00",
            flight_numbers=["AC201", "AC202"],
            status="scheduled"
        ),
    ],
    "AC12346": [
        Shift(
            shift_id="SH003",
            employee_id="AC12346",
            date=date(2026, 1, 5),
            start_time="05:00",
            end_time="17:00",
            flight_numbers=["AC301"],
            status="scheduled"
        ),
    ],
}


# Mock Leave Balances
MOCK_LEAVE_BALANCES = {
    "AC12345": LeaveBalance(employee_id="AC12345", sick_days_remaining=8, vacation_days_remaining= 12, personal_days_remaining=2),
    "AC12346": LeaveBalance(employee_id="AC12346", sick_days_remaining=10, vacation_days_remaining=18, personal_days_remaining=3),
    "AC12347": LeaveBalance(employee_id="AC12347", sick_days_remaining=10, vacation_days_remaining=15, personal_days_remaining=3),
    "AC12348": LeaveBalance(employee_id="AC12348", sick_days_remaining=7, vacation_days_remaining=14, personal_days_remaining=1),
}


# Mock Training Records
MOCK_TRAINING_RECORDS = {
    "AC12345": [
        TrainingRecord(
            training_id="TR001",
            employee_id="AC12345",
            training_name="Safety & Security Training",
            category="mandatory_annual",
            completion_date=date(2025, 11, 15),
            expiry_date=date(2026, 11, 15),
            status="completed",
            reminder_sent=False
        ),
        TrainingRecord(
            training_id="TR002",
            employee_id="AC12345",
            training_name="Emergency Procedures",
            category="crew_specific",
            completion_date=date(2025, 9, 10),
            expiry_date=date(2026, 3, 10),
            status="upcoming",
            reminder_sent=True
        ),
        TrainingRecord(
            training_id="TR003",
            employee_id="AC12345",
            training_name="First Aid Certification",
            category="certification",
            completion_date=date(2024, 2, 20),
            expiry_date=date(2027, 2, 20),
            status="completed",
            reminder_sent=False
        ),
    ],
    "AC12346": [
        TrainingRecord(
            training_id="TR004",
            employee_id="AC12346",
            training_name="Anti-Harassment & Diversity",
            category="mandatory_annual",
            completion_date=date(2024, 12, 1),
            expiry_date=date(2026, 12, 1),
            status="completed",
            reminder_sent=False
        ),
    ],
}


# Mock OT Requests
MOCK_OT_REQUESTS = {
    "AC12347": [
        OTRequest(
            request_id="OT001",
            employee_id="AC12347",
            request_date=date(2026, 1, 3),
            ot_date=date(2026, 1, 10),
            hours=4.0,
            reason="Coverage for absent colleague",
            status="approved",
            approver_id="AC00125"
        ),
    ],
}


# Mock RO Swap Requests
MOCK_RO_REQUESTS = {
    "AC12345": [
        ROSwapRequest(
            request_id="RO001",
            employee_id="AC12345",
            request_date=date(2026, 1, 2),
            original_ro_date=date(2026, 1, 15),
            requested_ro_date=date(2026, 1, 20),
            reason="Family event",
            status="pending",
            approver_id=None
        ),
    ],
}


def get_employee(employee_id: str) -> Optional[Employee]:
    """Get employee by ID"""
    return MOCK_EMPLOYEES.get(employee_id)


def get_employee_shifts(employee_id: str, target_date: Optional[date] = None) -> List[Shift]:
    """Get shifts for an employee, optionally filtered by date"""
    shifts = MOCK_SHIFTS.get(employee_id, [])
    if target_date:
        shifts = [s for s in shifts if s.date == target_date]
    return shifts


def get_all_employees() -> List[Employee]:
    """Get all employees"""
    return list(MOCK_EMPLOYEES.values())


def get_leave_balance(employee_id: str) -> Optional[LeaveBalance]:
    """Get leave balance for an employee"""
    return MOCK_LEAVE_BALANCES.get(employee_id)


def get_training_records(employee_id: str) -> List[TrainingRecord]:
    """Get training records for an employee"""
    return MOCK_TRAINING_RECORDS.get(employee_id, [])


def get_ot_requests(employee_id: str) -> List[OTRequest]:
    """Get OT requests for an employee"""
    return MOCK_OT_REQUESTS.get(employee_id, [])


def get_ro_requests(employee_id: str) -> List[ROSwapRequest]:
    """Get RO swap requests for an employee"""
    return MOCK_RO_REQUESTS.get(employee_id, [])


def create_ot_request(employee_id: str, ot_date: date, hours: float, reason: str) -> OTRequest:
    """Create a new OT request"""
    import uuid
    from datetime import datetime
    
    request = OTRequest(
        request_id=f"OT{str(uuid.uuid4())[:8].upper()}",
        employee_id=employee_id,
        request_date=datetime.now().date(),
        ot_date=ot_date,
        hours=hours,
        reason=reason,
        status="pending",
        approver_id=None
    )
    
    if employee_id not in MOCK_OT_REQUESTS:
        MOCK_OT_REQUESTS[employee_id] = []
    MOCK_OT_REQUESTS[employee_id].append(request)
    
    return request


def create_ro_request(employee_id: str, original_ro_date: date, requested_ro_date: date, reason: str) -> ROSwapRequest:
    """Create a new RO swap request"""
    import uuid
    from datetime import datetime
    
    request = ROSwapRequest(
        request_id=f"RO{str(uuid.uuid4())[:8].upper()}",
        employee_id=employee_id,
        request_date=datetime.now().date(),
        original_ro_date=original_ro_date,
        requested_ro_date=requested_ro_date,
        reason=reason,
        status="pending",
        approver_id=None
    )
    
    if employee_id not in MOCK_RO_REQUESTS:
        MOCK_RO_REQUESTS[employee_id] = []
    MOCK_RO_REQUESTS[employee_id].append(request)
    
    return request
