import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AssessmentRecord
from app.schemas import (
    AIActResult,
    AssessmentDetail,
    AssessmentInput,
    AssessmentSummary,
    ClassifyRequest,
    ClassifyResponse,
    SaveAssessmentRequest,
    SaveAssessmentResponse,
)
from app.services import legal_sources
from app.services.classify import classify
from app.services.pdf_service import generate_pdf_report

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/meta/legal-sources")
def get_legal_sources() -> dict:
    return {
        "explorer_url": legal_sources.EXPLORER_URL,
        "regulation_label": legal_sources.REGULATION_LABEL,
        "wizard_step_sources": {
            str(k): [{"label": label, "url": url} for label, url in v]
            for k, v in legal_sources.WIZARD_STEP_SOURCES.items()
        },
        "classification_sources": {
            k: [{"label": label, "url": url} for label, url in v]
            for k, v in legal_sources.CLASSIFICATION_SOURCES.items()
        },
        "core_articles": [
            {"label": label, "url": url} for label, url in legal_sources.CORE_ARTICLE_LINKS
        ],
    }


@router.post("/classify", response_model=ClassifyResponse)
def classify_assessment(payload: ClassifyRequest) -> ClassifyResponse:
    result = classify(payload.assessment)
    return ClassifyResponse(result=result)


@router.get("/assessments", response_model=list[AssessmentSummary])
def list_assessments(db: Session = Depends(get_db)) -> list[AssessmentSummary]:
    rows = db.query(AssessmentRecord).order_by(AssessmentRecord.timestamp.desc()).all()
    return [
        AssessmentSummary(
            id=r.id,
            projektname=r.projektname,
            fachbereich=r.fachbereich,
            classification=r.classification,
            timestamp=r.timestamp,
        )
        for r in rows
    ]


@router.get("/assessments/{assessment_id}", response_model=AssessmentDetail)
def get_assessment(assessment_id: int, db: Session = Depends(get_db)) -> AssessmentDetail:
    row = db.get(AssessmentRecord, assessment_id)
    if not row:
        raise HTTPException(status_code=404, detail="Assessment nicht gefunden.")
    raw = json.loads(row.raw_data)
    return AssessmentDetail(
        id=row.id,
        projektname=row.projektname,
        fachbereich=row.fachbereich,
        classification=row.classification,
        timestamp=row.timestamp,
        assessment=AssessmentInput.model_validate(raw.get("assessment", {})),
        ai_act_result=AIActResult.model_validate(raw.get("ai_act_result", {})),
        raw_data=raw,
    )


@router.post("/assessments", response_model=SaveAssessmentResponse)
def save_assessment(payload: SaveAssessmentRequest, db: Session = Depends(get_db)) -> SaveAssessmentResponse:
    now = datetime.now(timezone.utc)
    export = {
        "assessment": payload.assessment.model_dump(),
        "ai_act_result": payload.ai_act_result.model_dump(),
        "timestamp": now.isoformat(),
    }
    existing = (
        db.query(AssessmentRecord)
        .filter(AssessmentRecord.projektname == payload.assessment.projektname)
        .first()
    )
    if existing:
        existing.fachbereich = payload.assessment.fachbereich
        existing.classification = payload.ai_act_result.classification
        existing.timestamp = now
        existing.raw_data = json.dumps(export, ensure_ascii=False)
        db.commit()
        db.refresh(existing)
        return SaveAssessmentResponse(id=existing.id, message="Assessment aktualisiert.")

    row = AssessmentRecord(
        projektname=payload.assessment.projektname,
        fachbereich=payload.assessment.fachbereich,
        classification=payload.ai_act_result.classification,
        timestamp=now,
        raw_data=json.dumps(export, ensure_ascii=False),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return SaveAssessmentResponse(id=row.id, message="Assessment gespeichert.")


@router.delete("/assessments/{assessment_id}")
def delete_assessment(assessment_id: int, db: Session = Depends(get_db)) -> dict[str, str]:
    row = db.get(AssessmentRecord, assessment_id)
    if not row:
        raise HTTPException(status_code=404, detail="Assessment nicht gefunden.")
    db.delete(row)
    db.commit()
    return {"message": "Assessment gelöscht."}


@router.post("/assessments/pdf")
def pdf_from_payload(payload: SaveAssessmentRequest) -> Response:
    try:
        pdf_bytes = generate_pdf_report(payload.assessment, payload.ai_act_result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    filename = f"KI-Assessment_{payload.assessment.projektname.replace(' ', '_')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/assessments/{assessment_id}/pdf")
def pdf_from_db(assessment_id: int, db: Session = Depends(get_db)) -> Response:
    row = db.get(AssessmentRecord, assessment_id)
    if not row:
        raise HTTPException(status_code=404, detail="Assessment nicht gefunden.")
    raw = json.loads(row.raw_data)
    assessment = AssessmentInput.model_validate(raw.get("assessment", {}))
    result = AIActResult.model_validate(raw.get("ai_act_result", {}))
    try:
        pdf_bytes = generate_pdf_report(assessment, result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    filename = f"KI-Assessment_{assessment.projektname.replace(' ', '_')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
