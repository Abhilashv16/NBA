from concurrent.futures import ThreadPoolExecutor
from agents.document_agent import analyse_job_description
from agents.matching_agent import evaluate_cv_directly
from core.scoring_engine import score_evaluation

def parse_job_node(state):
    if state.get("job_requirements"):
        return {"job_requirements": state["job_requirements"]}
    return {"job_requirements": analyse_job_description(state["job_text"])}

def parse_candidates_node(state):
    return {"profiles": state.get("cv_documents", [])}

def matching_node(state):
    job = state["job_requirements"]
    docs = state.get("cv_documents", [])
    evaluations, errors = [], list(state.get("errors", []))

    def _run_one(doc):
        filename, cv_text = doc
        ev = evaluate_cv_directly(cv_text, filename, job)
        return score_evaluation(ev, job)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(_run_one, d): d[0] for d in docs}
        for future, filename in futures.items():
            try:
                evaluations.append(future.result())
            except Exception as exc:
                errors.append(f"{filename}: {exc}")

    return {"evaluations": evaluations, "errors": errors}

def verification_node(state):
    evaluations = state.get("evaluations", [])
    verifications = [ev.verification for ev in evaluations if ev.verification]
    return {"evaluations": evaluations, "verifications": verifications}