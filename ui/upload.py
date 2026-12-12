import streamlit as st
from core.document_loader import extract_text
from workflow.graph import build_graph
from database.db_manager import save_evaluations

def render_upload():
    job = st.session_state.get("job_requirements")
    if not job:
        st.warning("Set up and approve a Job Rubric in Step 1 before uploading CVs.")
        return

    if not st.session_state.get("rubric_approved"):
        st.warning("Your rubric is still in Draft mode. Approve it in Step 1 to lock your criteria weights.")

    files = st.file_uploader("Drop candidate CVs (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    st.caption("Parallel Gemini extraction, rubric scoring, and verification audit enabled.")

    if st.button("Run Candidate Evaluation", icon=":material/play_arrow:", type="primary", disabled=not files):
        docs, errors = [], []
        for f in files:
            try:
                docs.append((f.name, extract_text(f)))
            except Exception as exc:
                errors.append(f"{f.name}: {exc}")

        for err in errors:
            st.warning(err)
        if not docs:
            return

        with st.status(f"Processing {len(docs)} candidate(s) with Gemini...", expanded=True) as status:
            st.write("Parsing CVs, matching rubric evidence, and auditing claims...")
            result = build_graph().invoke({
                "job_text": st.session_state.get("job_text", ""),
                "job_requirements": job,
                "cv_documents": docs,
            })
            evaluations = result.get("evaluations", [])
            if evaluations:
                save_evaluations(evaluations)
                status.update(label=f"Evaluated and audited {len(evaluations)} candidate(s)!", state="complete")
            else:
                status.update(label="Evaluation finished with errors.", state="error")

        for error in result.get("errors", []):
            st.error(error)