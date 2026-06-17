"""ORM -> API DTO mapping with computed presentation fields."""

from __future__ import annotations

from app.core.config import settings
from app.domain.clinical import CLASS_NAMES, risk_score
from app.models.patient import Patient
from app.models.scan import Scan
from app.schemas.patient import PatientOut
from app.schemas.scan import PatientBrief, ScanOut


def _urls_for(scan: Scan) -> tuple[str, str]:
    # image_path is stored as "uploads/originals/<hash>.<ext>"
    image_url = "/" + scan.image_path.lstrip("/")
    thumbnail_url = f"/{settings.upload_dir}/thumbnails/{scan.image_hash}.jpg"
    return image_url, thumbnail_url


def scan_to_out(scan: Scan) -> ScanOut:
    image_url, thumbnail_url = _urls_for(scan)
    class_name = (
        CLASS_NAMES[scan.severity]
        if scan.severity is not None and 0 <= scan.severity <= 4
        else ("Ungradable" if scan.status == "ungradable" else None)
    )
    risk = (
        risk_score(scan.severity, scan.confidence or 0.0)
        if scan.severity is not None
        else None
    )
    patient = (
        PatientBrief.model_validate(scan.patient) if scan.patient is not None else None
    )
    return ScanOut(
        id=scan.id,
        created_at=scan.created_at,
        status=scan.status,
        severity=scan.severity,
        class_name=class_name,
        confidence=scan.confidence,
        risk_score=risk,
        quality_score=scan.quality_score,
        processing_time_ms=scan.processing_time_ms,
        model_name=scan.model_name,
        findings=scan.findings_json or [],
        explanation=scan.explanation,
        recommendation=scan.recommendation,
        image_hash=scan.image_hash,
        image_url=image_url,
        thumbnail_url=thumbnail_url,
        patient=patient,
        uploaded_by=scan.uploaded_by,
        assigned_to=scan.assigned_to,
        assignee_name=getattr(getattr(scan, "assignee", None), "full_name", None),
    )


def patient_to_out(patient: Patient, scan_count: int = 0) -> PatientOut:
    out = PatientOut.model_validate(patient)
    out.scan_count = scan_count
    return out
