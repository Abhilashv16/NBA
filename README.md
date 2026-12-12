# NBA Job Analyser

A human-in-the-loop recruitment support prototype using Streamlit, LangGraph, LangChain and Gemini.

## Setup
1. Use Python 3.10+ (a fresh virtual environment is recommended).
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Gemini API key.
4. `streamlit run app.py`

## Workflow
- Analyse one job description.
- Review the extracted requirements.
- Upload CVs in PDF, DOCX or TXT format.
- Inspect candidate evaluations, fit scores and evidence coverage.
- Review the generated invitation draft; no email is sent by this starter.

## Important limitations
- The extracted job rubric should be reviewed and approved by a human before CV evaluation. This starter displays the extracted rubric but does not yet provide a full rubric editor/approval lock.
- Scanned PDF OCR is not enabled.
- Scores are evidence-based decision-support signals, not hiring decisions or predictions of future performance.
- `Not evidenced` is treated as unknown and excluded from the fit-score denominator; evidence coverage is reported separately.
- Add production-grade authentication, access controls, retention/deletion, audit logging, rate limiting, retries and testing before using real candidate data.
- Do not use protected or irrelevant personal attributes in evaluation. A recruiter must make all hiring decisions.
- Email sending is intentionally not implemented.
