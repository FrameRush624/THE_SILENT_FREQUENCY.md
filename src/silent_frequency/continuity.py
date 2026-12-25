"""Small, deterministic checks for the story's immutable continuity rules."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Finding:
    code: str
    message: str

CANONICAL_FACTS = {
    "ethan_birth_year": 1997,
    "ethan_age_in_2029": 32,
    "daniel_birth_year": 1984,
    "daniel_disappearance_year": 2008,
    "daniel_age_at_disappearance": 24,
    "archive_creation_year": 1974,
    "clock_time": "03:17",
}

def validate_canon() -> list[Finding]:
    findings: list[Finding] = []
    if 2029 - CANONICAL_FACTS["ethan_birth_year"] != CANONICAL_FACTS["ethan_age_in_2029"]:
        findings.append(Finding("ETHAN_TIMELINE", "Ethan's age and birth year conflict."))
    if CANONICAL_FACTS["daniel_disappearance_year"] - CANONICAL_FACTS["daniel_birth_year"] != CANONICAL_FACTS["daniel_age_at_disappearance"]:
        findings.append(Finding("DANIEL_TIMELINE", "Daniel's age and disappearance year conflict."))
    if CANONICAL_FACTS["archive_creation_year"] >= CANONICAL_FACTS["ethan_birth_year"]:
        findings.append(Finding("FILE_ANOMALY", "Subject 017 archive date must predate Ethan's birth."))
    return findings

def validate_text(text: str) -> list[Finding]:
    findings = validate_canon()
    if "The Observer" in text and any(word in text.lower() for word in ("attacks ethan", "runs after ethan", "speaks to ethan")):
        findings.append(Finding("OBSERVER_RULE", "The Observer must remain silent, motionless/slow, and nonviolent."))
    if "03:17" not in text:
        findings.append(Finding("CLOCK_MOTIF", "Consider whether the 03:17 motif should appear in this asset."))
    return findings
