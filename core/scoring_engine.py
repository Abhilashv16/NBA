import re
from difflib import SequenceMatcher
from models.evaluation import CandidateEvaluation

STATUS_POINTS = {
    "Demonstrated": 5.0,
    "Partially demonstrated": 2.5,
    "Not evidenced": None,
    "Contradicted/unmet": 0.0,
}

def _norm(text: str) -> str:
    text = re.sub(r"^\d+[\.\)\-]\s*", "", text.strip().lower())
    text = re.sub(r"\(.*?\)", "", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())

def _match_criterion(item_name: str, index: int, job_criteria: list):
    target = _norm(item_name)
    norm_map = {_norm(c.name): c for c in job_criteria}

    if target in norm_map:
        return norm_map[target]

    best_c, best_score = None, 0.0
    for c in job_criteria:
        cand = _norm(c.name)
        if target in cand or cand in target:
            return c
        score = SequenceMatcher(None, target, cand).ratio()
        if score > best_score:
            best_score = score
            best_c = c

    if best_score >= 0.55:
        return best_c

    if index < len(job_criteria):
        return job_criteria[index]
    return None

def score_evaluation(evaluation: CandidateEvaluation, job) -> CandidateEvaluation:
    if not job or not job.criteria:
        return evaluation

    total_rubric_weight = sum(c.weight for c in job.criteria) or 100.0
    weighted_fit, assessed_weight = 0.0, 0.0

    for idx, item in enumerate(evaluation.criteria):
        criterion = _match_criterion(item.criterion, idx, job.criteria)
        if not criterion:
            continue
        item.criterion = criterion.name
        points = STATUS_POINTS.get(item.status)
        if points is None:
            continue
        norm_weight = (criterion.weight / total_rubric_weight) * 100.0
        weighted_fit += (points / 5.0) * norm_weight
        assessed_weight += norm_weight

    evaluation.fit_score = round(weighted_fit, 2)
    evaluation.evidence_coverage = round(assessed_weight, 2)
    evaluation.score_note = (
        "Fit score reflects weighted demonstrated evidence across assessable criteria; "
        "evidence coverage shows the percentage of total rubric weight found in the CV."
    )
    return evaluation