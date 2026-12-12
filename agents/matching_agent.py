from langchain_core.prompts import ChatPromptTemplate
from services.gemini_service import get_llm
from models.evaluation import CandidateEvaluation

def evaluate_cv_directly(cv_text: str, filename: str, job_requirements) -> CandidateEvaluation:
    schema_llm = get_llm().with_structured_output(CandidateEvaluation)
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Extract the candidate's name and evaluate the raw CV text directly against the JOB RUBRIC.
Rules:
1. Evaluate EVERY criterion in JOB RUBRIC using its exact criterion name.
2. Allowed status values: 'Demonstrated', 'Partially demonstrated', 'Not evidenced', or 'Contradicted/unmet'.
3. Cite direct verbatim excerpts and [Page X] numbers from the CV as evidence.
4. 'Not evidenced' means the CV does not mention it—never treat silence as proof of incompetence.
5. Write `overall_summary` as exactly 3 crisp sentences:
   - Sentence 1 (Profile & Fit): Current role/degree and overall alignment with the target role.
   - Sentence 2 (Strongest Proof): Concrete technical skills/projects demonstrated with metrics or tools.
   - Sentence 3 (Key Gap / Risk): Primary unverified criterion, missing constraint, or interview focus area.
6. Self-audit your own findings inside `verification`: verify every cited quote actually exists in the CV and flag any contradictions, missing hard constraints, or unsupported claims.
7. Ignore age, gender, nationality, religion, photo, marital status, or other protected traits."""),
        ("human", "JOB RUBRIC:\n{job}\n\nFILENAME: {filename}\nCV TEXT:\n{cv_text}")
    ]).invoke({
        "job": job_requirements.model_dump_json(),
        "filename": filename,
        "cv_text": cv_text,
    })
    result = schema_llm.invoke(prompt)
    result.candidate_name = result.candidate_name or filename
    result.source_filename = filename
    if result.verification:
        result.verification.candidate_name = result.candidate_name
    return result