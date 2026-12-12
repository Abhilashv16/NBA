import streamlit as st
from database.db_manager import load_evaluations, delete_evaluation
from ui.styles import status_badge

def render_candidate_analysis():
    results = load_evaluations()
    if not results:
        st.info("Evaluate candidates first.")
        return

    names = [f"{e.candidate_name or e.source_filename}  ·  Fit: {e.fit_score:.1f}  ({e.source_filename})" for e in results]
    sel_col, del_col = st.columns([4, 1.2], vertical_alignment="bottom")
    selected = sel_col.selectbox("Select Candidate", range(len(results)), format_func=lambda i: names[i])
    ev = results[selected]

    if del_col.button("Delete Candidate", icon=":material/delete:", use_container_width=True):
        delete_evaluation(ev.source_filename)
        st.rerun()

    with st.container(border=True):
        left, right = st.columns([2.4, 1], gap="medium")
        with left:
            st.markdown(f"### {ev.candidate_name or ev.source_filename}")
            st.caption(f"Source CV: `{ev.source_filename}`")
            st.write(ev.overall_summary)
        with right:
            st.metric("Job Fit Score", f"{ev.fit_score:.1f} / 100")
            st.metric("Evidence Coverage", f"{ev.evidence_coverage:.1f}%")

    if ev.verification and ev.verification.flags:
        with st.expander(f"Verification Audit Flags ({len(ev.verification.flags)})", expanded=True):
            for flag in ev.verification.flags:
                st.warning(flag)

    col_s, col_g = st.columns(2)
    with col_s:
        with st.container(border=True):
            st.markdown("**Key Strengths**")
            for s in ev.strengths or ["None listed."]:
                st.markdown(f"- {s}")
    with col_g:
        with st.container(border=True):
            st.markdown("**Missing Information & Documented Gaps**")
            for item in (ev.documented_gaps + ev.missing_information) or ["None listed."]:
                st.markdown(f"- {item}")

    st.markdown("### Criterion-by-Criterion Evidence")
    for item in ev.criteria:
        with st.container(border=True):
            top_l, top_r = st.columns([3, 1])
            top_l.markdown(f"**{item.criterion}**")
            top_r.markdown(status_badge(item.status), unsafe_allow_html=True)

            if item.evidence:
                st.markdown(f'<div class="evidence-quote">"{item.evidence}"</div>', unsafe_allow_html=True)
            else:
                st.caption("No direct CV evidence found for this criterion.")

            if item.clarification_question:
                st.info(f"**Suggested Interview Question:** {item.clarification_question}")