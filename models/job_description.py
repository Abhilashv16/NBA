from pydantic import BaseModel, Field

class JobCriterion(BaseModel):
    name: str
    description: str = ""
    weight: float = Field(ge=0, le=100)
    mandatory: bool = False

class JobRequirements(BaseModel):
    role_title: str = "Unspecified role"
    summary: str = ""
    criteria: list[JobCriterion] = []
    responsibilities: list[str] = []
    qualifications: list[str] = []
