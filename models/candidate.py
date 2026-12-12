from pydantic import BaseModel, Field

class EvidenceItem(BaseModel):
    claim: str
    excerpt: str = ""
    page: int | None = None

class CandidateProfile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    skills: list[str] = []
    education: list[str] = []
    experience: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []
    evidence: list[EvidenceItem] = []
    source_filename: str = ""
