from typing import Literal
from pydantic import BaseModel, Field

StatusType = Literal[
    "Demonstrated",
    "Partially demonstrated",
    "Not evidenced",
    "Contradicted/unmet",
]

class CriterionAssessment(BaseModel):
    criterion: str
    status: StatusType
    evidence: str = ""
    strengths: list[str] = []
    gaps: list[str] = []
    clarification_question: str = ""

class VerificationResult(BaseModel):
    candidate_name: str = ""
    supported_findings: list[str] = []
    flags: list[str] = []
    verification_summary: str = ""

class CandidateEvaluation(BaseModel):
    candidate_name: str = ""
    source_filename: str = ""
    criteria: list[CriterionAssessment] = []
    overall_summary: str = ""
    strengths: list[str] = []
    missing_information: list[str] = []
    documented_gaps: list[str] = []
    fit_score: float | None = None
    evidence_coverage: float | None = None
    score_note: str = ""
    verification: VerificationResult | None = None