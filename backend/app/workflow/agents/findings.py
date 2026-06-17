"""Agent 3 — Findings Extraction.

Normalizes the raw findings from the classifier into the controlled clinical
vocabulary with patient-friendly descriptions. Deterministic (no extra model
call) so findings are consistent and auditable.
"""

from __future__ import annotations

from app.domain.clinical import FINDINGS_VOCAB
from app.schemas.classification import Finding
from app.workflow.state import WorkflowState


def _match(raw: str) -> tuple[str, str]:
    key = raw.strip().lower()
    if key in FINDINGS_VOCAB:
        return key, FINDINGS_VOCAB[key]
    for vocab_key, desc in FINDINGS_VOCAB.items():
        if vocab_key in key or key in vocab_key:
            return vocab_key, desc
    return raw.strip(), "Observed retinal finding."


def findings_agent(state: WorkflowState) -> WorkflowState:
    classification = state.get("classification")
    findings: list[Finding] = []
    seen: set[str] = set()
    if classification:
        for raw in classification.raw_findings:
            name, desc = _match(raw)
            if name.lower() in seen:
                continue
            seen.add(name.lower())
            findings.append(Finding(name=name, description=desc))
    return {**state, "findings": findings}
