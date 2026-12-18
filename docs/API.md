# API quick reference

- `GET /health` — liveness check
- `GET /api/dashboard` — dashboard counts
- `GET /api/residents` — seeded synthetic residents
- `POST /api/assessments/upload?resident_id=...` — multipart PDF upload
- `GET /api/suggestions` — review drafts
- `POST /api/suggestions/{id}/review` — JSON `{ "decision": "approve|reject", "reviewer": "..." }`
- `GET /api/tasks` — workflow tasks
- `PATCH /api/tasks/{id}?status=Open|In%20Progress|Completed` — update task state
- `GET /api/audit` — audit events

Interactive OpenAPI docs are available at `/docs` while the API is running.
