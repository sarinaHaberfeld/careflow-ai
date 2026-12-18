# Build and verification status

- Python source compilation: passed.
- Backend API tests: 3 passed.
- Frontend dependency installation/build: not verified; package installation timed out in the build environment. Run `npm install && npm run build` locally.
- Sample synthetic PDF: generated with PyMuPDF.

Known demo limitations: authentication and role enforcement are not implemented; SQLite is used by default; policy retrieval is a documented extension point rather than a production vector database; scanned-PDF OCR and background jobs are not implemented. This is a portfolio MVP, not a production healthcare system.
