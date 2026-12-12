def rank_candidates(evaluations):
    return sorted(
        evaluations,
        key=lambda e: (e.fit_score or 0, e.evidence_coverage or 0),
        reverse=True
    )
