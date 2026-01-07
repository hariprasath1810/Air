# 🧪 Quick Test Guide - Air Canada HR Assistant Demo

## Prerequisites
- ✅ Backend running on port 8000
- ✅ Frontend running on port 3000
- ✅ Gemini API key configured

---

## 🎬 **Demo Script**

### **Scenario 1: Overtime Request** (2 minutes)
**Goal**: Show automated OT request workflow

1. Open http://localhost:3000
2. Start chat with Employee ID: `AC12347`
3. **Say**: "I need to request overtime"
4. **AI asks**: "What date do you need to work overtime?"
5. **Say**: "Next Friday"
6. **AI asks**: "How many hours of overtime are you requesting?"
7. **Say**: "6 hours"
8. **AI asks**: "Please provide a reason..."
9. **Say**: "Peak season coverage"
10. **AI responds**: ✅ Confirmation with Request ID

**Expected Result**: Automated OT request creation with pending approval status

---

### **Scenario 2: RO Swap Request** (2 minutes)
**Goal**: Demonstrate schedule flexibility

1. Continue same chat session
2. **Say**: "I want to swap my RO day"
3. **AI asks**: "What is your current scheduled RO date?"
4. **Say**: "January 15"
5. **AI asks**: "What date would you like to swap to?"
6. **Say**: "January 22"
7. **AI asks**: "Please provide a reason..."
8. **Say**: "Doctor appointment"
9. **AI responds**: ✅ RO swap request submitted

**Expected Result**: RO swap request created for crew scheduling review

---

### **Scenario 3: Training Compliance** (1 minute)
**Goal**: Show proactive training management

1. Start new chat with Employee ID: `AC12345`
2. **Say**: "What training do I need to complete?"
3. **AI responds**: Formatted list showing:
   - ⚠️ Upcoming training (Emergency Procedures expires soon)
   - ✅ Completed training with dates
   - Link to Learning Portal

**Expected Result**: Personalized training dashboard

---

### **Scenario 4: Leave Balance Inquiry** (30 seconds)
**Goal**: Quick self-service info

1. Continue chat
2. **Say**: "How many sick days do I have left?"
3. **AI responds**: Leave balance details from employee profile

**Expected Result**: Accurate leave balance from knowledge base

---

### **Scenario 5: Policy Question** (30 seconds)
**Goal**: Knowledge base retrieval

1. **Say**: "What are the overtime rules?"
2. **AI responds**: Complete OT policy details:
   - Eligibility criteria
   - 1.5x rate
   - Manager approval required
   - Max hours
   - Blackout periods

**Expected Result**: Accurate policy information from knowledge base

---

### **Scenario 6: General HR Question** (30 seconds)

1. **Say**: "What is the dress code?"
2. **AI responds**: 
   - Crew: Mandatory uniform
   - Office: Business casual
   - Casual Friday allowed

**Expected Result**: Quick answer without escalation

---

## 🔍 **Validation Checklist**

### **Functional Tests**
- [ ] OT request creates unique Request ID
- [ ] RO swap shows original → new date
- [ ] Training shows overdue/upcoming/completed sections
- [ ] Leave balances are accurate per employee
- [ ] Bilingual support works (EN/FR)
- [ ] DEBUG command shows API connection status

### **UX Tests**
- [ ] Conversational flow feels natural
- [ ] AI asks for missing information gracefully
- [ ] confirmations are clear and formatted
- [ ] No errors in console (F12 Developer Tools)

### **Knowledge Base Tests**
- [ ] Overtime policy questions answered
- [ ] Regular off policy explained
- [ ] Training requirements detailed
- [ ] General HR questions answered

---

## 🐛 **Troubleshooting**

### **If OT/RO requests fail:**
```bash
# Check backend logs
# Look for Python errors in terminal

# Verify imports
cd backend
.\venv\Scripts\python -c "from app.models.employee import create_ot_request, create_ro_request; print('✅ Imports OK')"
```

### **If training data doesn't show:**
```bash
# Verify mock data loaded
.\venv\Scripts\python -c "from app.models.employee import get_training_records; print(get_training_records('AC12345'))"
```

### **If knowledge base seems incomplete:**
```bash
# Check knowledge_base.py loaded
.\venv\Scripts\python -c "from app.data.knowledge_base import get_knowledge_base_context; print('✅ KB Loaded')"
```

---

## 📊 **Employee Test Data**

| Employee ID | Name | Leave Balance | Training Status | Pending Requests |
|-------------|------|---------------|----------------|------------------|
| AC12345 | Sarah Chen | 8 sick, 12 vac | 3 trainings (1 upcoming) | 1 RO swap |
| AC12346 | Jean-Pierre Dubois | 10 sick, 18 vac | 1 training | None |
| AC12347 | Michael Thompson | 10 sick, 15 vac | None | None |
| AC12348 | Marie Tremblay | 7 sick, 14 vac | None | None |

---

## 🎯 **Success Criteria**

Your demo is successful if:
1. ✅ All 6 scenarios complete without errors
2. ✅ OT and RO requests generate unique IDs
3. ✅ Training status shows personalized data
4. ✅ Knowledge base answers are accurate
5. ✅ Conversational flow feels natural
6. ✅ No fallback to "I don't know" for implemented features

---

## 📞 **Live Demo Tips**

1. **Start with simple**: Begin with "Hello" to show greeting
2. **Build complexity**: Progress from questions → requests
3. **Show personalization**: Use different employee IDs
4. **Highlight automation**: Emphasize "no human needed" for routine requests
5. **Demonstrate compliance**: Show training tracking and policy adherence

---

## 🚀 **Quick Start Commands**

```bash
# Terminal 1: Backend
cd "C:\Users\HariprasathG\Documents\Air Canada\backend"
.\venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd "C:\Users\HariprasathG\Documents\Air Canada\frontend"
npm run dev

# Open browser
start http://localhost:3000
```

---

*Ready to demo! 🎉*
