# CareFlow AI

**Clinical documentation → evidence-linked, reviewable workflows.**

CareFlow AI is a full-stack portfolio prototype demonstrating document ingestion, structured extraction, retrieval-assisted draft suggestions, human approval, task management, and auditability. It uses fictional residents and synthetic documents only. It is not clinically validated, a medical device, or HIPAA-compliant production software.

## Features
- React + TypeScript dashboard with resident directory, assessment intake, review queue, tasks, and audit history.
- FastAPI REST API with SQLite for a frictionless local demo (PostgreSQL-ready configuration is documented).
- PDF text extraction with PyMuPDF, upload validation, structured observations, and source-page references.
- Pluggable AI provider: deterministic demo mode works without credentials; OpenAI mode is enabled server-side with `OPENAI_API_KEY`.
- Evidence-linked draft suggestions. Human approval is required before a task can be created.
- Simple role-aware demo workflow and append-only audit events.

## Quick start

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```
API: http://localhost:8000 · Swagger: http://localhost:8000/docs

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Demo API is preconfigured to `http://localhost:8000`.

### Docker
```bash
docker compose up --build
```

## Demo credentials
This portfolio demo intentionally has no real authentication or real role enforcement. Do not deploy this configuration or put real patient data into it.

## OpenAI mode
Set `AI_PROVIDER=openai` and `OPENAI_API_KEY=...` in `backend/.env`. The key is read only by the backend. If no key is configured, use `AI_PROVIDER=demo`. The demo provider returns deterministic synthetic suggestions.

## Architecture
```mermaid
flowchart LR
  U[Care team user] --> FE[React + TypeScript]
  FE --> API[FastAPI]
  API --> PDF[PDF extraction]
  API --> RAG[Approved synthetic policy retrieval]
  API --> AI[AI provider: demo / OpenAI]
  API --> DB[(SQLite demo DB)]
  API --> AUD[Audit events]
  AI --> DRAFT[Evidence-linked draft suggestions]
  DRAFT --> HUMAN[Human reviewer]
  HUMAN -->|approve| TASK[Workflow task]
```

## Safety boundaries
- AI output is a **draft for qualified staff review**, not clinical direction.
- The backend owns authorization and state transitions; the model cannot execute tools or write to the database.
- Each suggestion includes supporting source references where available; missing evidence is explicitly flagged.
- A task is created only after a reviewer approves a suggestion.
- Real deployment would require clinical validation, threat modelling, formal access controls, encryption, tenant isolation testing, audit retention, vendor agreements/BAAs where applicable, and legal/compliance review. This demo does not claim HIPAA or SOC 2 compliance.

## Tests
```bash
cd backend
pytest
```

## Project structure
```text
backend/       FastAPI app, models, services, tests
frontend/      React + TypeScript UI
sample-data/   Fictional assessment PDF and policy snippets
docs/          Architecture, AI design, security, API notes
scripts/       Utility scripts
```
