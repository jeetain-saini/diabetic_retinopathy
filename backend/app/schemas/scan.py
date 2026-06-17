from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class PatientBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    patient_identifier: str
    first_name: str
    last_name: str


class ScanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    status: str
    severity: Optional[int] = None
    class_name: Optional[str] = None
    confidence: Optional[float] = None
    risk_score: Optional[float] = None
    quality_score: Optional[float] = None
    processing_time_ms: Optional[int] = None
    model_name: Optional[str] = None
    findings: list[Any] = []
    explanation: Optional[str] = None
    recommendation: Optional[dict] = None
    image_hash: str
    image_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    patient: Optional[PatientBrief] = None
    uploaded_by: Optional[uuid.UUID] = None
    assigned_to: Optional[uuid.UUID] = None
    assignee_name: Optional[str] = None


class ScanNoteCreate(BaseModel):
    body: str


class ScanNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    body: str
    author_id: Optional[uuid.UUID] = None
    author_name: Optional[str] = None
    created_at: datetime


class AssignRequest(BaseModel):
    assignee_id: Optional[uuid.UUID] = None


class ScanCreateResponse(BaseModel):
    """Upload response: the persisted scan + the full structured report."""

    scan: ScanOut
    report: Optional[dict] = None
    deduplicated: bool = False
