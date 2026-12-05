
from fastapi import FastAPI, HTTPException,Query

from .models import ConversationRequest,BatchAuditRequest
from .verification.policy_engine import PolicyEngine
from .database import (
    initialize_database,
    save_audit_report,
    save_audit_reports,
    get_audit_report,
    get_audit_reports
)


app = FastAPI(
    title="VoiceGuard AI",
    description="AI Voice Agent Safety and Invariant Verification",
    version="1.0.0"
)

engine = PolicyEngine()


@app.on_event("startup")
def startup():
    initialize_database()


@app.get("/")
def home():
    return {
        "message": "Welcome to VoiceGuard AI",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/audit")
def audit_conversation(request: ConversationRequest):
    report = engine.audit(request)

    save_audit_report(report)

    return report



@app.post("/audit/batch")
def audit_batch(request: BatchAuditRequest):
    reports = []

    for conversation in request.conversations:
        report = engine.audit(conversation)
        reports.append(report)

    save_audit_reports(reports)

    return {
        "message": "Batch audit completed",
        "total_calls": len(reports),
        "reports": reports
    }



@app.get("/audit/{call_id}")
def retrieve_audit_report(call_id: str):
    report = get_audit_report(call_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Audit report not found"
        )

    return report



@app.get("/audits")
def list_audit_reports(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    return get_audit_reports(limit, offset)

