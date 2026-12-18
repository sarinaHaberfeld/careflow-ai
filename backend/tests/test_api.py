import os
os.environ["DATABASE_URL"] = "sqlite:///./test_careflow.db"
from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        r=client.get('/health'); assert r.status_code==200 and r.json()['status']=='ok'

def test_seeded_residents():
    with TestClient(app) as client:
        r=client.get('/api/residents'); assert r.status_code==200 and len(r.json()) >= 6

def test_suggestions_initially_empty_or_list():
    with TestClient(app) as client:
        r=client.get('/api/suggestions'); assert r.status_code==200 and isinstance(r.json(), list)

def test_upload_requires_review_then_approval_creates_task():
    from pathlib import Path
    sample = Path(__file__).resolve().parents[2] / 'sample-data' / 'sample-assessment.pdf'
    with TestClient(app) as client:
        residents = client.get('/api/residents').json()
        response = client.post(f"/api/assessments/upload?resident_id={residents[0]['id']}", files={'file': ('sample-assessment.pdf', sample.read_bytes(), 'application/pdf')})
        assert response.status_code == 200
        drafts = client.get('/api/suggestions').json()
        pending = next(item for item in drafts if item['assessment_id'] == response.json()['assessment_id'])
        assert pending['status'] == 'pending'
        before = len(client.get('/api/tasks').json())
        reviewed = client.post(f"/api/suggestions/{pending['id']}/review", json={'decision':'approve','reviewer':'Test Reviewer'})
        assert reviewed.status_code == 200
        assert reviewed.json()['task'] is not None
        assert len(client.get('/api/tasks').json()) == before + 1
