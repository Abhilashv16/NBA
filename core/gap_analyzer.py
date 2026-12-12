def clarification_questions(evaluation):
    questions = []
    for item in evaluation.criteria:
        if item.status in ("Not evidenced", "Partially demonstrated"):
            questions.append(item.clarification_question or
                             f"Could you provide an example demonstrating: {item.criterion}?")
    return questions
