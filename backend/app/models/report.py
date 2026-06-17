from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, UUIDMixin
from app.core.types import GUID

if TYPE_CHECKING:
    from app.models.scan import Scan


class Report(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "reports"

    scan_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("scans.id", ondelete="CASCADE"), unique=True, index=True
    )
    report_json: Mapped[dict] = mapped_column(JSON)

    scan: Mapped["Scan"] = relationship(back_populates="report")
