"""Clinical domain knowledge for diabetic retinopathy (ICDR scale).

Recommendations and follow-up intervals are *deterministic rules*, not LLM
output. Safety-critical guidance must be auditable and reproducible - the LLM
is used for perception (image -> findings) and natural-language explanation,
never for the final care pathway.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class Severity(IntEnum):
    NO_DR = 0
    MILD = 1
    MODERATE = 2
    SEVERE = 3
    PROLIFERATIVE = 4


CLASS_NAMES = ["No DR", "Mild", "Moderate", "Severe", "Proliferative DR"]

# UI severity colors (kept in sync with the frontend design tokens).
SEVERITY_COLORS = {
    0: "#10b981",  # emerald
    1: "#84cc16",  # lime
    2: "#f59e0b",  # amber
    3: "#f97316",  # orange
    4: "#ef4444",  # red
}

# Canonical retinal findings vocabulary -> patient-friendly description.
FINDINGS_VOCAB = {
    "microaneurysms": "Tiny balloon-like swellings in retinal capillaries - the earliest sign of DR.",
    "dot-blot hemorrhages": "Small intraretinal bleeds from damaged vessels.",
    "flame hemorrhages": "Superficial nerve-fiber-layer bleeds.",
    "hard exudates": "Yellow lipid/protein deposits from leaking vessels.",
    "soft exudates": "Cotton-wool spots indicating retinal nerve-fiber ischemia.",
    "cotton wool spots": "Pale retinal patches from microinfarcts of the nerve-fiber layer.",
    "venous beading": "Irregular venous caliber signalling significant ischemia.",
    "irma": "Intraretinal microvascular abnormalities - pre-proliferative shunts.",
    "neovascularization": "New, fragile abnormal vessels - the hallmark of proliferative DR.",
    "vitreous hemorrhage": "Bleeding into the vitreous from neovascular vessels.",
    "macular edema": "Retinal thickening at the macula threatening central vision.",
}


@dataclass(frozen=True)
class CarePathway:
    referral_recommended: bool
    urgency: str          # routine | soon | urgent | immediate
    follow_up_interval: str
    actions: tuple[str, ...]


# ICDR-aligned care pathway per severity grade.
_CARE_PATHWAYS: dict[int, CarePathway] = {
    0: CarePathway(False, "routine", "12 months", (
        "Continue annual diabetic eye screening.",
        "Optimize glycemic, blood-pressure, and lipid control.",
    )),
    1: CarePathway(False, "routine", "12 months", (
        "Annual screening; reinforce systemic risk-factor control.",
    )),
    2: CarePathway(True, "soon", "3-6 months", (
        "Refer to an ophthalmologist for assessment.",
        "Re-image in 3-6 months to monitor progression.",
    )),
    3: CarePathway(True, "urgent", "within 1 month", (
        "Urgent ophthalmology referral.",
        "Assess for diabetic macular edema and pre-proliferative change.",
    )),
    4: CarePathway(True, "immediate", "within 1-2 weeks", (
        "Immediate retina-specialist referral.",
        "Evaluate for pan-retinal photocoagulation / anti-VEGF therapy.",
    )),
}


def care_pathway(label: int) -> CarePathway:
    return _CARE_PATHWAYS[int(label)]


def risk_score(label: int, confidence: float) -> float:
    """0-100 composite risk. Severity dominates; confidence modulates."""
    base = (int(label) / 4.0) * 100.0
    return round(base * (0.65 + 0.35 * float(confidence)), 1)


def referral_recommended(label: int) -> bool:
    return care_pathway(label).referral_recommended
