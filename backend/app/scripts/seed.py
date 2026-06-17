"""Seed real database rows so the dashboard has live data to render.

This inserts genuine DB records (a user, patients, scans, reports) — not
hardcoded frontend mock data. It does NOT call Gemini: severities are assigned
directly so seeding is deterministic, free, and offline. Safe to delete the rows
afterwards. Idempotent: skips if scans already exist.

Run:  cd backend && ../.venv/python.exe -m app.scripts.seed
"""

from __future__ import annotations

import asyncio
import io
import random
from datetime import datetime, timedelta, timezone

from PIL import Image
from sqlalchemy import func, select

from app.core.database import get_sessionmaker
from app.core.storage import save_upload
from app.domain.clinical import CLASS_NAMES, FINDINGS_VOCAB, care_pathway, risk_score
from app.models.patient import Patient
from app.models.report import Report
from app.models.scan import Scan
from app.models.user import User

random.seed(7)

FINDINGS_BY_SEV = {
    0: [],
    1: ["microaneurysms"],
    2: ["microaneurysms", "dot-blot hemorrhages", "hard exudates"],
    3: ["dot-blot hemorrhages", "venous beading", "irma", "cotton wool spots"],
    4: ["neovascularization", "vitreous hemorrhage", "macular edema"],
}
SEVERITY_WEIGHTS = [0.38, 0.22, 0.18, 0.12, 0.10]
PATIENTS = [
    ("A. Sharma", "M", 58), ("R. Mehta", "F", 64), ("S. Iyer", "M", 47),
    ("K. Rao", "F", 71), ("P. Nair", "M", 52), ("D. Gupta", "F", 39),
]


def _image_bytes(seed: int) -> bytes:
    rng = random.Random(seed)
    img = Image.new("RGB", (320, 320), (40, 12, 12))
    px = img.load()
    for _ in range(4000):
        x, y = rng.randrange(320), rng.randrange(320)
        px[x, y] = (rng.randint(80, 200), rng.randint(20, 80), rng.randint(20, 60))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


async def main() -> None:
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        existing = await session.scalar(select(func.count()).select_from(Scan))
        if existing:
            print(f"Seed skipped: {existing} scans already present.")
            return

        user = await session.scalar(select(User).limit(1))
        if not user:
            user = User(email="admin@retinaiq.com", full_name="Dr. Admin", role="admin")
            session.add(user)
            await session.flush()

        patients: list[Patient] = []
        for i, (name, gender, age) in enumerate(PATIENTS, start=1):
            first, last = name.split(". ")
            p = Patient(
                patient_identifier=f"MRN-{4800 + i}",
                first_name=first.replace(".", ""),
                last_name=last,
                age=age,
                gender=gender,
                phone=f"+91-90000-000{i:02d}",
            )
            session.add(p)
            patients.append(p)
        await session.flush()

        now = datetime.now(timezone.utc)
        for n in range(28):
            severity = random.choices(range(5), weights=SEVERITY_WEIGHTS)[0]
            confidence = round(random.uniform(0.78, 0.97), 2)
            data = _image_bytes(n)
            storage = save_upload(data, "image/jpeg")
            pathway = care_pathway(severity)
            findings = [{"name": f, "description": FINDINGS_VOCAB.get(f, "")} for f in FINDINGS_BY_SEV[severity]]
            created = now - timedelta(days=random.randint(0, 6), hours=random.randint(0, 23))

            scan = Scan(
                patient_id=random.choice(patients).id,
                uploaded_by=user.id,
                image_path=storage["image_path"],
                image_hash=storage["image_hash"],
                severity=severity,
                confidence=confidence,
                findings_json=findings,
                explanation=f"Findings consistent with {CLASS_NAMES[severity]} diabetic retinopathy.",
                recommendation={
                    "referral_recommended": pathway.referral_recommended,
                    "urgency": pathway.urgency,
                    "follow_up_interval": pathway.follow_up_interval,
                    "actions": list(pathway.actions),
                },
                quality_score=round(random.uniform(0.45, 0.9), 2),
                processing_time_ms=random.randint(6000, 12000),
                model_name="gemini:gemini-2.5-flash",
                status="completed",
                created_at=created,
            )
            session.add(scan)
            await session.flush()
            session.add(Report(scan_id=scan.id, report_json={
                "label": severity, "class_name": CLASS_NAMES[severity],
                "confidence": confidence, "risk_score": risk_score(severity, confidence),
            }))

        await session.commit()
        print("Seeded: 1 user, 6 patients, 28 scans + reports.")


if __name__ == "__main__":
    asyncio.run(main())
