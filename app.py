import streamlit as st
from ui.styles import inject_custom_css, render_header
from ui.dashboard import render_dashboard
from ui.job_setup import render_job_setup
from ui.upload import render_upload
from ui.leaderboard import render_leaderboard
from ui.candidate_analysis import render_candidate_analysis
from ui.email_center import render_email_center
from database.db_manager import init_db, load_evaluations, clear_evaluations
from config import GEMINI_MODEL, GOOGLE_API_KEY

st.set_page_config(page_title="NBA Job Analyser", page_icon=":material/work_outline:", layout="wide")
inject_custom_css()
init_db()

def _top_bar(title: str, subtitle: str):
    eval_count = len(load_evaluations())
    col_h, col_del = st.columns([5, 1.2], vertical_alignment="center")
    with col_h:
        render_header(title, subtitle)
    with col_del:
        if eval_count > 0:
            if st.button(
                f"Clear All ({eval_count})",
                icon=":material/delete_sweep:",
                use_container_width=True,
                help="Delete all stored candidate evaluations immediately",
            ):
                clear_evaluations()
                st.rerun()

def page_dashboard():
    _top_bar("Overview", "Pipeline summary and candidate fit distribution")
    render_dashboard()

def page_job():
    _top_bar("Job Rubric", "Extract, weight, and lock evaluation criteria")
    render_job_setup()

def page_upload():
    _top_bar("Evaluate CVs", "Batch parse resumes and run evidence-grounded scoring")
    render_upload()

def page_leaderboard():
    _top_bar("Leaderboard", "Ranked candidate comparison across weighted rubric criteria")
    render_leaderboard()

def page_analysis():
    _top_bar("Candidate Analysis", "Criterion-by-criterion evidence citations and audit flags")
    render_candidate_analysis()

def page_outreach():
    _top_bar("Reports & Outreach", "Export PDF summaries and send verified interview invitations")
    render_email_center()

nav = st.navigation({
    "Overview": [
        st.Page(page_dashboard, title="Dashboard", icon=":material/dashboard:", default=True),
    ],
    "Hiring Pipeline": [
        st.Page(page_job, title="1. Job Rubric", icon=":material/rule:"),
        st.Page(page_upload, title="2. Evaluate CVs", icon=":material/upload_file:"),
    ],
    "Review & Action": [
        st.Page(page_leaderboard, title="3. Leaderboard", icon=":material/leaderboard:"),
        st.Page(page_analysis, title="4. Candidate Analysis", icon=":material/person_search:"),
        st.Page(page_outreach, title="5. Reports & Outreach", icon=":material/mail:"),
    ],
})

with st.sidebar:
    jd = st.session_state.get("job_requirements")
    approved = st.session_state.get("rubric_approved", False)
    st.caption("WORKSPACE")
    st.markdown(f"**Role:** {jd.role_title if jd else 'Not set'}")
    st.markdown(f"**Rubric:** {'Approved' if approved else ('Draft' if jd else 'Pending')}")
    st.markdown(f"**Model:** `{GEMINI_MODEL}` {'🟢' if GOOGLE_API_KEY else '🔴'}")

nav.run()