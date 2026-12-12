from typing import TypedDict, Any

class HiringState(TypedDict, total=False):
    job_text: str
    job_requirements: Any
    cv_documents: list
    profiles: list
    evaluations: list
    verifications: list
    errors: list
