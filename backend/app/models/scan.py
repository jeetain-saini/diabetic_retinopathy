from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, UUIDMixin
from app.core.types import GUID

if TYPE_CHECKING:
    from app.models.patient import Patient
    from app.models.report import Report


class Scan(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "scans"

    patient_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=True
    )
    uploaded_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id"), index=True, nullable=True
    )
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id"), index=True, nullable=True
    )

    image_path: Mapped[str] = mapped_column(String(512))
    image_hash: Mapped[str] = mapped_column(String(64), index=True)

    severity: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)  # ICDR 0-4
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    findings_json: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendation: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    quality_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    processing_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    # Lifecycle status (drives the UI badge): completed|ungradable|failed
    status: Mapped[str] = mapped_column(String(24), default="completed", index=True)

    patient: Mapped[Optional["Patient"]] = relationship(back_populates="scans")
    report: Mapped[Optional["Report"]] = relationship(
        back_populates="scan", uselist=False, cascade="all, delete-orphan"
    )
    # View-only relationship for worklist display (eager-loaded in queries).
    assignee = relationship("User", foreign_keys="Scan.assigned_to", viewonly=True)
