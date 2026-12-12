import streamlit as st
from database.db_manager import load_evaluations
from services.email_service import build_invitation, send_email
from services.report_service import create_summary_pdf

def render_email_center():
    results = sorted(load_evaluations(), key=lambda e: e.fit_score or 0, reverse=True)
    if not results:
        st.info("Evaluate candidates first.")
        return

    jd = st.session_state.get("job_requirements")
    default_role = jd.role_title if jd else "Target Role"

    pdf = create_summary_pdf(results, role_title=default_role)
    st.download_button(
        "Download Candidate Summary PDF",
        pdf,
        "nba_candidate_summary.pdf",
        "application/pdf",
        icon=":material/picture_as_pdf:",
    )
    st.divider()

    selected = st.selectbox(
        "Select Candidate",
        range(len(results)),
        format_func=lambda i: f"{results[i].candidate_name or results[i].source_filename} (Fit: {results[i].fit_score:.1f})",
    )
    ev = results[selected]

    col1, col2, col3 = st.columns(3)
    candidate_name = col1.text_input("Candidate Name", value=ev.candidate_name or ev.source_filename)
    recipient = col2.text_input("Recipient Email", value="test.candidate@ethereal.email")
    role = col3.text_input("Role Title", value=default_role)

    subject, body = build_invitation(candidate_name, role)
    final_subject = st.text_input("Email Subject", value=subject)
    final_body = st.text_area("Email Body", value=body, height=220)

    confirm = st.checkbox("I have verified the recipient address and approve sending this email.")
    if st.button("Send Email", icon=":material/send:", type="primary", disabled=not (confirm and recipient.strip())):
        try:
            send_email(recipient.strip(), final_subject, final_body)
            st.success(f"Sent to {recipient.strip()}! Check your Ethereal inbox or local SMTP terminal.")
        except Exception as exc:
            st.error(f"Failed to send email: {exc}")