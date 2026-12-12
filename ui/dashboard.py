import streamlit as st
import pandas as pd
import plotly.express as px
from database.db_manager import load_evaluations
from ui.styles import render_kpi

def render_dashboard():
    results = load_evaluations()
    jd = st.session_state.get("job_requirements")

    top_score = max((x.fit_score or 0 for x in results), default=0.0)
    avg_cov = sum((x.evidence_coverage or 0 for x in results)) / len(results) if results else 0.0
    strong_count = sum(1 for x in results if (x.fit_score or 0) >= 75)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi("Evaluated CVs", str(len(results)), f"{strong_count} Strong Fit (75+)", accent="#4F46E5")
    with c2:
        render_kpi("Top Fit Score", f"{top_score:.1f}", "Out of 100 pts", accent="#059669")
    with c3:
        render_kpi("Avg Coverage", f"{avg_cov:.1f}%" if results else "—", "Rubric evidence found", accent="#0284C7")
    with c4:
        render_kpi("Rubric Criteria", str(len(jd.criteria) if jd else 0), jd.role_title if jd else "No role set", accent="#D97706")

    st.markdown("<br>", unsafe_allow_html=True)

    if not results:
        st.markdown("### Quick Start Workflow")
        s1, s2, s3 = st.columns(3)
        with s1:
            with st.container(border=True):
                st.markdown("#### 01 · Build Job Rubric")
                st.write("Paste or upload your job description to auto-extract weighted criteria and lock your scoring sheet.")
        with s2:
            with st.container(border=True):
                st.markdown("#### 02 · Evaluate CVs")
                st.write("Drop PDF, DOCX, or TXT resumes for parallel Gemini extraction, scoring, and claim verification.")
        with s3:
            with st.container(border=True):
                st.markdown("#### 03 · Shortlist & Outreach")
                st.write("Compare ranked scores, inspect verbatim CV citations, export PDF reports, and send invites.")
        return

    df = pd.DataFrame([
        {
            "Candidate": e.candidate_name or e.source_filename,
            "Fit Score": float(e.fit_score or 0),
            "Evidence Coverage (%)": float(e.evidence_coverage or 0),
            "Bubble Size": max(float(e.fit_score or 0), 12.0),
        }
        for e in results
    ])

    col_chart, col_top = st.columns([2, 1], gap="large")
    with col_chart:
        st.markdown("#### Fit Score vs. Evidence Coverage")
        fig = px.scatter(
            df,
            x="Evidence Coverage (%)",
            y="Fit Score",
            text="Candidate",
            size="Bubble Size",
            color="Fit Score",
            color_continuous_scale=["#E11D48", "#D97706", "#0284C7", "#059669"],
            range_x=[0, 110],
            range_y=[0, 110],
        )
        fig.update_traces(textposition="top center", textfont=dict(color="#0F172A", size=12))
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            height=380,
            margin=dict(l=15, r=15, t=20, b=15),
            coloraxis_showscale=False,
            xaxis=dict(gridcolor="#E2E8F0"),
            yaxis=dict(gridcolor="#E2E8F0"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_top:
        st.markdown("#### Top Ranked Shortlist")
        for idx, ev in enumerate(results[:5], start=1):
            with st.container(border=True):
                st.markdown(f"**#{idx} · {ev.candidate_name or ev.source_filename}**")
                st.caption(f"Fit Score: **{ev.fit_score:.1f}** · Coverage: **{ev.evidence_coverage:.1f}%**")
                st.progress(min(int(ev.fit_score or 0), 100))