# Security and privacy notes

This repository is a local portfolio demonstration. It is **not HIPAA compliant**, SOC 2 certified, clinically validated, or approved for real resident information.

- Use fictional data only.
- Keep API keys in backend environment variables; never commit `.env`.
- Enforce authentication, authorization, facility/tenant isolation, encryption, audit integrity, retention, backups, and secure upload scanning before production.
- Execute deterministic permission and workflow logic in the backend, never in the LLM.
- A production healthcare deployment may require a HIPAA risk analysis, appropriate Business Associate Agreements, policies and procedures, workforce training, incident response, and independent legal/security review.
