from langchain_core.prompts import ChatPromptTemplate
from services.gemini_service import get_llm
from models.evaluation import VerificationResult

def verify_evaluation(profile, job, evaluation) -> VerificationResult:
    llm = get_llm().with_structured_output(VerificationResult)
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Audit the evaluation against the candidate profile and job rubric.
Flag unsupported evidence, contradictions, unclear claims and requirement-status mismatches.
Do not change scores or make a hiring decision. Missing CV evidence must not be described as proof
that a candidate lacks a skill."""),
        ("human", "JOB:\n{job}\nPROFILE:\n{profile}\nEVALUATION:\n{evaluation}")
    ]).invoke({
        "job": job.model_dump_json(),
        "profile": profile.model_dump_json(),
        "evaluation": evaluation.model_dump_json()
    })
    return llm.invoke(prompt)
