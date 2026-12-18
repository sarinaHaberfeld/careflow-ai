from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import uuid4
from pathlib import Path
import fitz, os
from .db import Base, engine, get_db, SessionLocal, Resident, Assessment, Suggestion, Task, AuditEvent
from .schemas import ResidentOut, SuggestionOut, TaskOut, ReviewRequest
from .ai import get_provider

Base.metadata.create_all(bind=engine)
app = FastAPI(title="CareFlow AI API", version="1.0.0", description="Synthetic-data portfolio workflow demo")
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def seed():
    db = SessionLocal()
    if not db.scalar(select(Resident).limit(1)):
        residents = [
            Resident(id="res-001",name="Eleanor Brooks",facility="Willow Creek Center",room="104A"),
            Resident(id="res-002",name="Arthur Bennett",facility="Willow Creek Center",room="208B"),
            Resident(id="res-003",name="Miriam Cole",facility="Willow Creek Center",room="116A"),
            Resident(id="res-004",name="Walter Hayes",facility="Lakeside Senior Living",room="12"),
            Resident(id="res-005",name="Grace Mitchell",facility="Lakeside Senior Living",room="18"),
            Resident(id="res-006",name="Henry Foster",facility="Lakeside Senior Living",room="21"),
        ]
        db.add_all(residents); db.commit()
    db.close()

@app.get("/health")
def health(): return {"status":"ok", "service":"careflow-ai-api"}

@app.get("/api/residents", response_model=list[ResidentOut])
def residents(db: Session = Depends(get_db)):
    return db.scalars(select(Resident).order_by(Resident.facility, Resident.name)).all()

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return {"resident_count":db.query(Resident).count(), "assessment_count":db.query(Assessment).count(), "pending_reviews":db.query(Suggestion).filter_by(status="pending").count(), "open_tasks":db.query(Task).filter(Task.status!="Completed").count(), "recent_activity":db.query(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(6).all()}

@app.get("/api/suggestions", response_model=list[SuggestionOut])
def suggestions(db: Session = Depends(get_db)):
    return db.scalars(select(Suggestion).order_by(Suggestion.id.desc())).all()

@app.get("/api/tasks", response_model=list[TaskOut])
def tasks(db: Session = Depends(get_db)):
    return db.scalars(select(Task).order_by(Task.created_at.desc())).all()

@app.get("/api/audit")
def audit(db: Session = Depends(get_db)):
    rows = db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(100)).all()
    return [{"id":x.id,"action":x.action,"actor":x.actor,"entity_type":x.entity_type,"entity_id":x.entity_id,"detail":x.detail,"created_at":x.created_at.isoformat()} for x in rows]

@app.post("/api/assessments/upload")
async def upload_assessment(resident_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    resident = db.get(Resident, resident_id)
    if not resident: raise HTTPException(404, "Resident not found")
    if not file.filename or not file.filename.lower().endswith(".pdf"): raise HTTPException(400, "Please upload a PDF file")
    raw = await file.read()
    if len(raw) > int(os.getenv("MAX_UPLOAD_MB", "10"))*1024*1024: raise HTTPException(413, "File exceeds upload limit")
    try:
        doc = fitz.open(stream=raw, filetype="pdf")
        pages = [f"Page {i+1}: {p.get_text()}" for i,p in enumerate(doc)]
        extracted = "\n".join(pages).strip()
    except Exception as e: raise HTTPException(400, f"Could not read PDF: {e}")
    if not extracted: raise HTTPException(422, "No selectable text found. This demo does not include OCR for scanned PDFs.")
    assessment_id = str(uuid4())
    assessment = Assessment(id=assessment_id,resident_id=resident_id,filename=file.filename,extracted_text=extracted)
    db.add(assessment)
    try: drafts = get_provider().analyze(extracted)
    except Exception as e: db.rollback(); raise HTTPException(502, f"AI analysis failed: {e}")
    created=[]
    for draft in drafts:
        s=Suggestion(id=str(uuid4()),assessment_id=assessment_id,title=str(draft["title"])[:200],summary=str(draft["summary"]),rationale=str(draft["rationale"]),source_reference=str(draft["source_reference"]),review_role=str(draft["review_role"]),missing_info=str(draft["missing_info"]),status="pending")
        db.add(s); created.append(s)
    db.add(AuditEvent(id=str(uuid4()),action="assessment.uploaded_and_analyzed",actor="Demo User",entity_type="assessment",entity_id=assessment_id,detail=f"Uploaded {file.filename} for {resident.name}; {len(created)} draft(s) created."))
    db.commit()
    return {"assessment_id":assessment_id,"filename":file.filename,"resident":resident.name,"pages":len(pages),"suggestions_created":len(created),"status":"processed","notice":"AI output is draft-only and requires qualified human review."}

@app.post("/api/suggestions/{suggestion_id}/review")
def review(suggestion_id: str, payload: ReviewRequest, db: Session = Depends(get_db)):
    s=db.get(Suggestion,suggestion_id)
    if not s: raise HTTPException(404,"Suggestion not found")
    if s.status != "pending": raise HTTPException(409,"Suggestion has already been reviewed")
    if payload.decision not in {"approve","reject"}: raise HTTPException(400,"Decision must be approve or reject")
    if payload.edited_title: s.title=payload.edited_title[:200]
    s.status="approved" if payload.decision=="approve" else "rejected"
    task=None
    if payload.decision=="approve":
        task=Task(id=str(uuid4()),suggestion_id=s.id,title=s.title,assignee=s.review_role,priority="Normal",status="Open")
        db.add(task)
    db.add(AuditEvent(id=str(uuid4()),action=f"suggestion.{s.status}",actor=payload.reviewer,entity_type="suggestion",entity_id=s.id,detail=f"{s.title}; task_created={bool(task)}"))
    db.commit()
    return {"status":s.status,"task":TaskOut.model_validate(task).model_dump() if task else None,"message":"Task created after reviewer approval." if task else "Suggestion rejected; no task created."}

@app.patch("/api/tasks/{task_id}")
def update_task(task_id: str, status: str, db: Session = Depends(get_db)):
    task=db.get(Task,task_id)
    if not task: raise HTTPException(404,"Task not found")
    if status not in {"Open","In Progress","Completed"}: raise HTTPException(400,"Invalid task status")
    task.status=status
    db.add(AuditEvent(id=str(uuid4()),action="task.status_changed",actor="Demo User",entity_type="task",entity_id=task.id,detail=f"Status changed to {status}"))
    db.commit()
    return {"id":task.id,"status":task.status}
