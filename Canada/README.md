# Air Canada HR AI Assistant

A POC demonstrating AI-powered HR automation for absence reporting using LangGraph and Gemini.

## 🛫 Overview

This project showcases how Air Canada can automate high-volume, low-complexity HR interactions via chat and phone using AI agents while remaining compliant, bilingual, and auditable.

### Key Features

- **🤖 AI-Powered Chat**: Natural language conversation for absence reporting
- **🔄 LangGraph Workflow**: Intelligent orchestration of HR processes
- **✅ Policy Validation**: Automated compliance checking
- **👥 Human Escalation**: Seamless handoff to advisors for complex cases
- **📊 Audit Trail**: Complete logging for compliance
- **🌐 Bilingual**: English and French support

## 🏗️ Architecture

```
Frontend (Next.js)
├── Employee Chat UI
├── Advisor Console
├── Workflow Visualization
└── Audit Logs

Backend (FastAPI)
├── LangGraph Agent Orchestrator
├── Gemini-1.5-Flash Integration
├── Policy Validation Engine
└── Mock HRIS APIs
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Run the server
python run.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📁 Project Structure

```
Air Canada/
├── backend/
│   ├── app/
│   │   ├── agents/           # LangGraph workflow & Gemini client
│   │   ├── models/           # Pydantic schemas & data models
│   │   ├── routes/           # FastAPI endpoints
│   │   ├── services/         # HRIS, Policy, Audit services
│   │   ├── config.py         # App configuration
│   │   └── main.py           # FastAPI app entry
│   ├── requirements.txt
│   ├── run.py
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js pages
│   │   ├── components/       # React components
│   │   │   ├── Header/
│   │   │   ├── Chat/
│   │   │   ├── AdvisorConsole/
│   │   │   ├── Workflow/
│   │   │   └── AuditLogs/
│   │   └── lib/              # API client
│   └── package.json
│
└── README.md
```

## 🎨 UI Screens

### 1. Employee Chat Screen
The main demo screen showing AI replacing HR calls:
- WhatsApp-style chat interface
- Language toggle (EN/FR)
- Confirmation cards for absence requests

### 2. Advisor Console
Shows human escalation and control:
- Pending requests list
- Conversation transcript
- AI recommendation with confidence score
- Approve/Reject actions

### 3. Workflow Visualization
Explains AI decisions visually:
- Step-by-step flow
- Current step highlighting
- AI vs Human handling indicators

### 4. Audit Logs
For compliance and transparency:
- Timestamped event logs
- Filtering by employee, event type
- Export functionality

## 🔌 API Endpoints

### Chat
- `POST /chat/start` - Start new session
- `POST /chat/message` - Send message
- `GET /chat/session/{id}/workflow` - Get workflow state

### Absence
- `POST /absence/report` - Report absence directly
- `GET /absence/request/{id}` - Get request status
- `GET /absence/leave-balance/{employee_id}` - Check leave balance

### Advisor
- `GET /advisor/pending` - Get pending escalations
- `POST /advisor/action` - Approve/Reject request

### Audit
- `GET /audit/logs` - Get audit logs
- `GET /audit/session/{id}/transcript` - Get session transcript
- `GET /audit/export/{id}` - Export logs

## 🎯 Demo Script

### Scenario 1: Auto-Approved Absence
```
Employee: "I'm not feeling well and can't come to work today."
AI: "I understand. Let me process your sick leave request for today..."
AI: "✓ Your absence has been approved and recorded."
```

### Scenario 2: Escalated Request
```
Employee: "I need tomorrow off for personal reasons."
AI: "I'll process your request. However, due to short notice for your position, 
     this has been forwarded to an HR advisor for review."
[Request appears in Advisor Console]
```

## 🔐 Configuration

### Google API Key
Required for Gemini AI functionality. Without it, the system runs in demo mode with mock responses.

Set via:
1. Environment variable: `GOOGLE_API_KEY=your_key`
2. `.env` file in backend directory
3. Settings API: `POST /settings/api-key`

## 📊 Success Metrics

| Metric | Target |
|--------|--------|
| Automation Rate | >70% |
| Avg Interaction Time | <2 mins |
| Escalation Clarity | 100% explainable |
| Demo Completion | <10 mins |

## 🛡️ Compliance Features

- **Audit Trail**: Every action logged with timestamp
- **Decision Transparency**: AI reasoning captured
- **Human Override**: Always available escalation path
- **Bilingual**: Full EN/FR support

## 🎨 Design System

### Colors (Air Canada Brand)
| Purpose | Color |
|---------|-------|
| Primary | `#D71920` (Air Canada Red) |
| Secondary | `#1C1C1C` (Dark Charcoal) |
| Background | `#F7F7F7` (Soft White) |
| Accent | `#6E6E6E` (Cool Grey) |
| Success | `#2E7D32` (Muted Green) |
| Warning | `#F9A825` (Amber) |

### Typography
- Primary: Inter (Google Fonts)
- Clean, corporate aesthetic
- No emojis in formal messages

## 📄 License

Proprietary - Air Canada POC

---

Built with ❤️ for Air Canada HR Transformation
