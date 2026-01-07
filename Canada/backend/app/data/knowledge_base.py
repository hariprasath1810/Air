"""
Air Canada HR Knowledge Base
Comprehensive data for the AI HR Assistant to answer employee questions
"""

# =============================================================================
# COMPANY INFORMATION
# =============================================================================

COMPANY_INFO = {
    "name": "Air Canada",
    "founded": 1937,
    "headquarters": "Montreal, Quebec, Canada",
    "ceo": "Michael Rousseau",
    "employees": 36000,
    "hub_airports": ["Toronto Pearson (YYZ)", "Montreal-Trudeau (YUL)", "Vancouver (YVR)"],
    "fleet_size": 192,
    "destinations": 220,
    "website": "www.aircanada.com",
    "hr_email": "hr.support@aircanada.ca",
    "hr_phone": "1-888-247-2262",
    "intranet": "https://myhr.aircanada.ca"
}

# =============================================================================
# HR POLICIES
# =============================================================================

HR_POLICIES = {
    "sick_leave": {
        "annual_entitlement": 10,
        "unit": "days",
        "paid": True,
        "carryover": False,
        "notice_requirement": "As soon as reasonably possible, preferably before shift start",
        "documentation_required": "Medical certificate required for absences over 3 consecutive days",
        "probation_employees": "Pro-rated based on start date",
        "usage": "Can be used for personal illness, medical appointments, or caring for immediate family members"
    },
    "vacation": {
        "0-4_years": {"days": 15, "description": "3 weeks vacation"},
        "5-9_years": {"days": 20, "description": "4 weeks vacation"},
        "10-14_years": {"days": 25, "description": "5 weeks vacation"},
        "15+_years": {"days": 30, "description": "6 weeks vacation"},
        "carryover": "Up to 5 days can be carried over to next year",
        "blackout_periods": ["December 20-January 5", "March Break week", "Summer peak (July 1-August 31 limited)"],
        "booking_notice": "Minimum 2 weeks notice required, 4 weeks preferred",
        "approval_required": True
    },
    "personal_days": {
        "annual_entitlement": 3,
        "paid": True,
        "notice_requirement": "24 hours advance notice when possible",
        "documentation": "None required",
        "usage": "Personal matters, appointments, emergencies"
    },
    "bereavement": {
        "immediate_family": {"days": 5, "members": ["spouse", "parent", "child", "sibling"]},
        "extended_family": {"days": 3, "members": ["grandparent", "grandchild", "in-law", "aunt", "uncle"]},
        "paid": True,
        "documentation": "Death certificate or obituary may be requested"
    },
    "parental_leave": {
        "maternity": {"weeks": 17, "paid_top_up": "75% salary top-up for first 17 weeks"},
        "parental": {"weeks": 63, "description": "Can be shared between parents"},
        "paternity": {"weeks": 5, "paid": True, "description": "Immediately following birth/adoption"}
    },
    "family_emergency": {
        "annual_entitlement": 5,
        "paid": True,
        "notice": "As soon as possible",
        "usage": "Urgent family matters requiring immediate attention"
    },
    "remote_work": {
        "eligibility": "Desk-based roles only (not applicable to crew/operations)",
        "hybrid_policy": "3 days office, 2 days remote per week",
        "equipment_provided": ["Laptop", "Monitor", "Keyboard", "Mouse"],
        "internet_allowance": "$50/month"
    },
    "dress_code": {
        "crew": "Mandatory uniform as per brand standards",
        "office": "Business casual",
        "customer_facing": "Business professional",
        "casual_friday": True
    },
    "overtime": {
        "eligibility": "Non-exempt (hourly) employees only",
        "threshold": "Over 40 hours per week",
        "rate": "1.5x regular hourly rate",
        "approval_required": True,
        "advance_notice": "Manager approval required before working overtime",
        "double_time": "Sundays and statutory holidays",
        "max_weekly_hours": 60,
        "compensation": "Paid on next bi-weekly paycheck",
        "blackout_periods": ["Peak travel seasons - manager discretion"]
    },
    "regular_off": {
        "description": "Regular Off (RO) - Scheduled days off",
        "standard_schedule": "2 consecutive days off per week for full-time employees",
        "crew_schedule": "Varies based on bid schedule and seniority",
        "swap_policy": "Employee-initiated swaps allowed with manager approval",
        "advance_notice_swap": "Minimum 48 hours notice required",
        "blackout_periods": ["Peak travel seasons", "Holidays"],
        "bidding_system": "Monthly bid system based on seniority for crew",
        "approval_authority": "Direct manager or crew scheduling"
    },
    "training_requirements": {
        "mandatory_annual": [
            "Safety & Security Training",
            "Anti-Harassment & Diversity",
            "Data Privacy & Security",
            "Emergency Procedures (crew only)"
        ],
        "biennial": [
            "Workplace Violence Prevention",
            "Cybersecurity Awareness"
        ],
        "crew_specific": {
            "recurrent_training": "Annual for all cabin crew",
            "emergency_procedures": "Every 6 months",
            "service_excellence": "Annual refresher",
            "aircraft_specific": "Required for new aircraft types"
        },
        "certifications": {
            "first_aid": "Valid for 3 years",
            "cpr_aed": "Valid for 2 years",
            "dangerous_goods": "Valid for 2 years (crew only)"
        },
        "penalties": {
            "overdue_training": "Employee access restricted until completion",
            "compliance_deadline": "30 days after notification",
            "repeated_violations": "Disciplinary action up to termination"
        },
        "reminders": "Automated reminders sent 30, 14, and 7 days before deadline"
    }
}

# =============================================================================
# BENEFITS INFORMATION
# =============================================================================

BENEFITS = {
    "health_insurance": {
        "provider": "Sun Life Financial",
        "coverage": "100% premiums paid by Air Canada",
        "includes": [
            "Prescription drugs (80% coverage, $5000 annual max)",
            "Dental (80% basic, 50% major, $2500 annual max)",
            "Vision ($400 every 2 years for glasses/contacts)",
            "Paramedical services ($1000/year per practitioner)",
            "Mental health coverage ($3000/year)",
            "Hospital room (semi-private)"
        ],
        "family_coverage": "Spouse and dependent children under 25",
        "enrollment": "Within 31 days of hire date"
    },
    "life_insurance": {
        "basic": "2x annual salary (company paid)",
        "optional": "Up to 5x annual salary (employee paid)",
        "ad_and_d": "2x annual salary included"
    },
    "disability": {
        "short_term": "100% salary for 26 weeks",
        "long_term": "60% salary after 26 weeks until age 65"
    },
    "retirement": {
        "pension_plan": "Defined Benefit Pension Plan",
        "employee_contribution": "5-8% based on years of service",
        "company_match": "Up to 8%",
        "vesting": "2 years",
        "retirement_age": {"normal": 65, "early": 55, "early_reduction": "3% per year before 65"}
    },
    "employee_stock_purchase": {
        "program": "Air Canada Employee Share Purchase Plan",
        "discount": "15% off market price",
        "max_contribution": "10% of base salary"
    },
    "travel_benefits": {
        "personal_travel": "Unlimited standby travel on Air Canada",
        "companion_passes": "6 per year for family/friends",
        "zonal_travel": "Reduced rate confirmed bookings (50% off)",
        "interline_agreements": "Discounts on partner airlines",
        "hotel_discounts": "Up to 50% off at partner hotels",
        "car_rental": "25% off at Avis/Budget"
    },
    "employee_assistance_program": {
        "provider": "Morneau Shepell",
        "services": [
            "24/7 counseling support",
            "Financial advice",
            "Legal consultations",
            "Childcare/eldercare resources",
            "Stress management",
            "Substance abuse support"
        ],
        "phone": "1-800-387-4765",
        "sessions": "8 free counseling sessions per issue per year"
    },
    "wellness_program": {
        "gym_subsidy": "$500/year fitness reimbursement",
        "wellness_app": "Virgin Pulse with rewards",
        "annual_health_screening": "Free",
        "flu_shots": "Free on-site clinics",
        "smoking_cessation": "100% covered"
    },
    "education": {
        "tuition_reimbursement": "Up to $5,250/year for approved programs",
        "professional_development": "$1,500/year for courses and certifications",
        "language_training": "French and English courses provided free"
    }
}

# =============================================================================
# PAYROLL INFORMATION
# =============================================================================

PAYROLL = {
    "pay_frequency": "Bi-weekly (every 2 weeks)",
    "pay_days": "Friday",
    "direct_deposit": "Mandatory for all employees",
    "pay_stubs": "Available on MyHR portal",
    "tax_forms": {
        "T4": "Issued by end of February each year",
        "RL-1": "Quebec employees only"
    },
    "overtime": {
        "threshold": "Over 40 hours/week",
        "rate": "1.5x regular hourly rate",
        "approval_required": True,
        "double_time": "Sundays and statutory holidays"
    },
    "shift_premiums": {
        "evening": "$2.50/hour (6pm-12am)",
        "night": "$3.50/hour (12am-6am)",
        "weekend": "$2.00/hour"
    },
    "expense_reimbursement": {
        "submission_deadline": "Within 30 days of expense",
        "processing_time": "7-10 business days",
        "mileage_rate": "$0.61/km",
        "meal_allowance": {"breakfast": 15, "lunch": 20, "dinner": 35}
    }
}

# =============================================================================
# STATUTORY HOLIDAYS (Canada Federal)
# =============================================================================

STATUTORY_HOLIDAYS = {
    "2026": [
        {"date": "2026-01-01", "name": "New Year's Day", "observed": "January 1, 2026 (Thursday)"},
        {"date": "2026-04-03", "name": "Good Friday", "observed": "April 3, 2026 (Friday)"},
        {"date": "2026-05-18", "name": "Victoria Day", "observed": "May 18, 2026 (Monday)"},
        {"date": "2026-07-01", "name": "Canada Day", "observed": "July 1, 2026 (Wednesday)"},
        {"date": "2026-09-07", "name": "Labour Day", "observed": "September 7, 2026 (Monday)"},
        {"date": "2026-10-12", "name": "Thanksgiving Day", "observed": "October 12, 2026 (Monday)"},
        {"date": "2026-11-11", "name": "Remembrance Day", "observed": "November 11, 2026 (Wednesday)"},
        {"date": "2026-12-25", "name": "Christmas Day", "observed": "December 25, 2026 (Friday)"},
        {"date": "2026-12-26", "name": "Boxing Day", "observed": "December 26, 2026 (Saturday)"}
    ]
}

# =============================================================================
# CONTACT INFORMATION
# =============================================================================

CONTACTS = {
    "hr_general": {
        "email": "hr.support@aircanada.ca",
        "phone": "1-888-247-2262",
        "hours": "Monday-Friday 8am-6pm ET"
    },
    "payroll": {
        "email": "payroll@aircanada.ca",
        "phone": "1-888-247-2263"
    },
    "benefits": {
        "email": "benefits@aircanada.ca",
        "phone": "1-888-247-2264",
        "sun_life_portal": "www.sunlife.ca/aircanada"
    },
    "it_helpdesk": {
        "email": "it.support@aircanada.ca",
        "phone": "1-888-247-2265",
        "hours": "24/7"
    },
    "health_and_safety": {
        "email": "safety@aircanada.ca",
        "phone": "1-888-247-2266",
        "emergency": "911"
    },
    "employee_relations": {
        "email": "employee.relations@aircanada.ca",
        "phone": "1-888-247-2267"
    },
    "travel_benefits": {
        "portal": "travelbenefits.aircanada.ca",
        "email": "travelbenefits@aircanada.ca"
    },
    "learning_development": {
        "email": "learning@aircanada.ca",
        "portal": "learning.aircanada.ca"
    }
}

# =============================================================================
# CAREER & DEVELOPMENT
# =============================================================================

CAREER_DEVELOPMENT = {
    "performance_reviews": {
        "frequency": "Annual (January-February)",
        "mid_year_check_in": "July",
        "self_assessment": "Required before manager review",
        "goal_setting": "SMART goals methodology"
    },
    "internal_job_postings": {
        "portal": "careers.aircanada.ca/internal",
        "eligibility": "Minimum 1 year in current role",
        "preference": "Internal candidates considered first"
    },
    "promotions": {
        "criteria": ["Performance rating of 3+ (out of 5)", "Skills and qualifications", "Business need"],
        "salary_increase": "10-20% typical for promotions"
    },
    "mentorship_program": {
        "available": True,
        "duration": "12 months",
        "matching": "Based on career goals and expertise"
    },
    "leadership_development": {
        "programs": ["Emerging Leaders Program", "Senior Leadership Development", "Executive Coaching"],
        "nomination": "Manager recommendation required"
    }
}

# =============================================================================
# WORK SCHEDULES & ATTENDANCE
# =============================================================================

SCHEDULES = {
    "standard_hours": {
        "weekly": 40,
        "daily": 8,
        "start_times": ["7:00 AM", "8:00 AM", "9:00 AM"],
        "core_hours": "10:00 AM - 3:00 PM"
    },
    "crew_schedules": {
        "monthly_bid": "Based on seniority",
        "minimum_rest": "10 hours between shifts",
        "max_duty_period": "14 hours",
        "reserve_duty": "On-call availability required"
    },
    "time_tracking": {
        "system": "Kronos",
        "punch_in_out": "Required for hourly employees",
        "grace_period": "7 minutes",
        "missed_punch": "Report to supervisor within 24 hours"
    },
    "attendance_policy": {
        "occurrences": "6 occurrences in 12 months triggers review",
        "definition": "Each absence event counts as 1 occurrence",
        "exemptions": ["Approved FMLA", "Jury duty", "Bereavement"]
    }
}

# =============================================================================
# TRAINING & CERTIFICATIONS
# =============================================================================

TRAINING = {
    "mandatory": {
        "safety_training": "Annual refresher required",
        "security_awareness": "Every 2 years",
        "anti_harassment": "Every 2 years",
        "diversity_inclusion": "Annual",
        "data_privacy": "Annual"
    },
    "crew_specific": {
        "recurrent_training": "Annual for all crew",
        "emergency_procedures": "Every 6 months",
        "service_training": "Annual refresher",
        "aircraft_specific": "Upon new aircraft introduction"
    },
    "certifications": {
        "first_aid": "Valid for 3 years",
        "cpr_aed": "Valid for 2 years",
        "dangerous_goods": "Valid for 2 years"
    }
}

# =============================================================================
# FREQUENTLY ASKED QUESTIONS
# =============================================================================

FAQ = [
    {
        "question": "How do I report a sick day?",
        "answer": "You can report a sick day through this HR Assistant, by calling your supervisor directly, or through the MyHR portal. Please report before your shift starts if possible."
    },
    {
        "question": "How do I check my vacation balance?",
        "answer": "You can check your vacation balance on the MyHR portal under 'Time Off' section, or ask me and I can look it up for you."
    },
    {
        "question": "When do I get paid?",
        "answer": "Air Canada pays employees bi-weekly on Fridays. You can view your pay stubs on the MyHR portal."
    },
    {
        "question": "How do I update my direct deposit information?",
        "answer": "Log into MyHR portal, go to 'Personal Information' > 'Banking Details'. Changes take effect on the next pay cycle."
    },
    {
        "question": "What are my travel benefits?",
        "answer": "As an Air Canada employee, you get unlimited standby travel on Air Canada flights, 6 companion passes per year, and discounts on partner airlines, hotels, and car rentals."
    },
    {
        "question": "How do I book a flight using staff travel?",
        "answer": "Use the Travel Benefits portal at travelbenefits.aircanada.ca. Select 'Staff Travel', choose your route and date, and book as standby."
    },
    {
        "question": "What is the dress code?",
        "answer": "Crew members must wear the mandatory uniform. Office employees follow business casual, with Casual Fridays allowed."
    },
    {
        "question": "How do I submit an expense report?",
        "answer": "Submit expenses through the Concur system within 30 days of the expense. Processing takes 7-10 business days."
    },
    {
        "question": "Who do I contact for IT issues?",
        "answer": "Contact IT Helpdesk at 1-888-247-2265 (24/7) or email it.support@aircanada.ca."
    },
    {
        "question": "How do I apply for an internal job?",
        "answer": "Visit careers.aircanada.ca/internal to view and apply for internal postings. You need 1 year minimum in your current role."
    },
    {
        "question": "What mental health support is available?",
        "answer": "Our Employee Assistance Program (EAP) through Morneau Shepell offers 8 free counseling sessions per issue. Call 1-800-387-4765 (24/7)."
    },
    {
        "question": "How much vacation do I get?",
        "answer": "Vacation accrual depends on tenure: 0-4 years = 15 days, 5-9 years = 20 days, 10-14 years = 25 days, 15+ years = 30 days."
    },
    {
        "question": "Can I work from home?",
        "answer": "Our hybrid policy allows desk-based roles to work 3 days in office and 2 days remote. This doesn't apply to crew or operations roles."
    },
    {
        "question": "What's the gym subsidy?",
        "answer": "Air Canada provides a $500/year fitness reimbursement. Submit receipts through the MyHR portal."
    },
    {
        "question": "How do I get tuition reimbursement?",
        "answer": "You can get up to $5,250/year for approved education programs. Apply through the Learning portal before starting the course."
    }
]

# =============================================================================
# HELPER FUNCTION TO GET KNOWLEDGE BASE AS STRING
# =============================================================================

def get_knowledge_base_context() -> str:
    """
    Returns a formatted string of the entire knowledge base for use as AI context.
    """
    context = """
# AIR CANADA HR KNOWLEDGE BASE

## COMPANY OVERVIEW
Air Canada is Canada's largest airline, founded in 1937, headquartered in Montreal, Quebec.
- CEO: Michael Rousseau
- Employees: ~36,000
- Fleet: 192 aircraft serving 220+ destinations
- Main hubs: Toronto Pearson (YYZ), Montreal-Trudeau (YUL), Vancouver (YVR)

## LEAVE POLICIES

### Sick Leave
- 10 paid sick days per year
- Notify before shift start when possible
- Medical note required for 3+ consecutive days
- Can be used for personal illness or caring for family

### Vacation
- 0-4 years: 15 days (3 weeks)
- 5-9 years: 20 days (4 weeks)
- 10-14 years: 25 days (5 weeks)
- 15+ years: 30 days (6 weeks)
- Up to 5 days can carry over to next year
- Minimum 2 weeks notice required

### Personal Days
- 3 paid personal days per year
- 24 hours advance notice preferred

### Bereavement
- Immediate family (spouse, parent, child, sibling): 5 days
- Extended family (grandparent, in-law, etc.): 3 days

### Parental Leave
- Maternity: 17 weeks with 75% salary top-up
- Parental: Up to 63 weeks (shared between parents)
- Paternity: 5 paid days

## BENEFITS

### Health Insurance (Sun Life)
- 100% premiums paid by Air Canada
- Prescription drugs: 80% coverage, $5,000/year max
- Dental: 80% basic, 50% major, $2,500/year max
- Vision: $400 every 2 years
- Mental health: $3,000/year
- Family coverage included

### Retirement
- Defined Benefit Pension Plan
- Employee contributes 5-8%
- Company matches up to 8%
- Normal retirement at 65, early at 55

### Travel Benefits
- Unlimited standby travel on Air Canada
- 6 companion passes per year
- 50% off confirmed bookings (ZED)
- Partner airline discounts
- Up to 50% off hotels
- 25% off car rentals (Avis/Budget)

### Other Benefits
- Life insurance: 2x salary (company paid)
- Short-term disability: 100% for 26 weeks
- Long-term disability: 60% after 26 weeks
- $500/year fitness reimbursement
- $5,250/year tuition reimbursement
- 8 free EAP counseling sessions

## PAYROLL
- Bi-weekly pay (every 2 weeks on Fridays)
- Direct deposit mandatory
- Overtime: 1.5x after 40 hours/week
- Shift premiums: Evening $2.50/hr, Night $3.50/hr, Weekend $2.00/hr

## 2026 STATUTORY HOLIDAYS
- January 1: New Year's Day
- April 3: Good Friday
- May 18: Victoria Day
- July 1: Canada Day
- September 7: Labour Day
- October 12: Thanksgiving
- November 11: Remembrance Day
- December 25: Christmas Day
- December 26: Boxing Day

## KEY CONTACTS
- HR General: hr.support@aircanada.ca | 1-888-247-2262
- Payroll: payroll@aircanada.ca | 1-888-247-2263
- Benefits: benefits@aircanada.ca | 1-888-247-2264
- IT Helpdesk: it.support@aircanada.ca | 1-888-247-2265 (24/7)
- EAP: 1-800-387-4765 (24/7)
- Travel Benefits Portal: travelbenefits.aircanada.ca

## WORK POLICIES
- Standard work week: 40 hours
- Core hours: 10:00 AM - 3:00 PM
- Hybrid work: 3 days office, 2 days remote (for eligible roles)
- Dress code: Business casual (uniform for crew)
- Casual Friday allowed

## CAREER DEVELOPMENT
- Annual performance reviews (January-February)
- Internal job postings: careers.aircanada.ca/internal
- Minimum 1 year in role before applying internally
- Mentorship program available (12 months)
"""
    return context


def get_employee_context(employee_id: str) -> str:
    """
    Get specific employee context (from mock data)
    """
    # Import here to avoid circular dependency
    from ..models.employee import (
        get_employee, 
        get_leave_balance, 
        get_training_records,
        get_ot_requests,
        get_ro_requests
    )
    
    employee = get_employee(employee_id)
    if not employee:
        return "Employee not found in system."
    
    leave_balance = get_leave_balance(employee_id)
    training_records = get_training_records(employee_id)
    ot_requests = get_ot_requests(employee_id)
    ro_requests = get_ro_requests(employee_id)
    
    # Format leave balances
    leave_info = ""
    if leave_balance:
        leave_info = f"""
## LEAVE BALANCES
- Sick Days Remaining: {leave_balance.sick_days_remaining}
- Vacation Days Remaining: {leave_balance.vacation_days_remaining}
- Personal Days Remaining: {leave_balance.personal_days_remaining}
"""
    
    # Format training records
    training_info = ""
    if training_records:
        training_list = []
        for tr in training_records:
            status_emoji = "✅" if tr.status == "completed" else "⚠️" if tr.status == "upcoming" else "❌"
            training_list.append(f"  {status_emoji} {tr.training_name} - {tr.status.upper()} (Expires: {tr.expiry_date})")
        training_info = f"""
## TRAINING STATUS
{chr(10).join(training_list)}
"""
    
    # Format pending requests
    requests_info = ""
    pending_ot = [req for req in ot_requests if req.status == "pending"]
    pending_ro = [req for req in ro_requests if req.status == "pending"]
    
    if pending_ot or pending_ro:
        req_list = []
        for req in pending_ot:
            req_list.append(f"  - OT Request: {req.hours} hours on {req.ot_date} - PENDING")
        for req in pending_ro:
            req_list.append(f"  - RO Swap Request: {req.original_ro_date} → {req.requested_ro_date} - PENDING")
        requests_info = f"""
## PENDING REQUESTS
{chr(10).join(req_list)}
"""
    
    return f"""
## EMPLOYEE INFORMATION
- Name: {employee.full_name}
- ID: {employee.employee_id}
- Position: {employee.position}
- Department: {employee.department}
- Hire Date: {employee.hire_date}
- Manager: {employee.manager_id}
- Language Preference: {employee.language_preference}
{leave_info}{training_info}{requests_info}
"""
