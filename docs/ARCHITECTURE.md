# Architecture

The React client calls a FastAPI service over REST. FastAPI validates uploads, extracts selectable PDF text with PyMuPDF, invokes a provider abstraction, persists assessments and draft suggestions, and records audit events. SQLite is the default local database to make the demo easy to run; `DATABASE_URL` can point to PostgreSQL in a deployment environment.

The model is never given database credentials or direct tool access. It returns structured draft candidates only. The backend validates the response and persists it as `pending`. A reviewer decision endpoint enforces the state transition; task creation occurs only on approval.

```mermaid
sequenceDiagram
  participant UI as React UI
  participant API as FastAPI
  participant PDF as PDF extractor
  participant AI as AI provider
  participant DB as Database
  UI->>API: Upload assessment PDF
  API->>PDF: Extract page text
  PDF-->>API: Text + page labels
  API->>AI: Analyze bounded text
  AI-->>API: Structured draft candidates
  API->>DB: Save assessment + pending drafts + audit
  API-->>UI: Processing result
  UI->>API: Reviewer approves draft
  API->>DB: Save approval + create task + audit
```

## Production hardening backlog
Replace demo role selection with a real identity provider, enforce facility-level authorization on every query, use PostgreSQL migrations, add malware scanning and object storage for uploads, add OCR for scanned documents, implement rate limiting and background processing, and add observability and retention controls.
