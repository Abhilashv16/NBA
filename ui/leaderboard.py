import streamlit as st
import pandas as pd
import plotly.express as px
from core.ranking_engine import rank_candidates
from database.db_manager import load_evaluations, delete_evaluation
from ui.styles import render_kpi

def _verdict(score: float, coverage: float) -> str:
    if coverage < 30:
        return "◌ Insufficient Evidence"
    if score >= 75:
        return "★ Strong Fit"
    if score >= 45:
        return "◐ Partial Fit"
    return "✕ Low Fit"

def render_leaderboard():
    results = rank_candidates(load_evaluations())
    if not results:
        st.info("No candidate evaluations found. Upload CVs in Step 2.")
        return

    strong = sum(1 for e in results if (e.fit_score or 0) >= 75)
    partial = sum(1 for e in results if 45 <= (e.fit_score or 0) < 75)
    low = sum(1 for e in results if (e.fit_score or 0) < 45)

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi("Strong Fit (75+)", str(strong), "Ready for interview", accent="#059669")
    with k2:
        render_kpi("Partial Fit (45–74)", str(partial), "Review gaps before invite", accent="#D97706")
    with k3:
        render_kpi("Low Fit (<45)", str(low), "Below rubric threshold", accent="#E11D48")

    st.markdown("<br>", unsafe_allow_html=True)

    # Inline Single-Candidate Delete Bar
    del_col1, del_col2 = st.columns([4, 1.2], vertical_alignment="bottom")
    to_remove = del_col1.selectbox(
        "Manage Candidates",
        results,
        format_func=lambda e: f"{e.candidate_name or e.source_filename} ({e.source_filename}) — Fit: {e.fit_score:.1f}",
        label_visibility="collapsed",
    )
    if del_col2.button("Delete Selected", icon=":material/delete:", use_container_width=True):
        delete_evaluation(to_remove.source_filename)
        st.rerun()

    df = pd.DataFrame([
        {
            "Rank": f"#{i}",
            "Candidate": e.candidate_name or e.source_filename,
            "Verdict": _verdict(e.fit_score or 0.0, e.evidence_coverage or 0.0),
            "Fit Score": float(e.fit_score or 0.0),
            "Evidence Coverage (%)": float(e.evidence_coverage or 0.0),
            "Demonstrated": sum(1 for c in e.criteria if c.status == "Demonstrated"),
            "Partial": sum(1 for c in e.criteria if c.status == "Partially demonstrated"),
            "Not Evidenced": sum(1 for c in e.criteria if c.status == "Not evidenced"),
            "Audit Flags": len(e.verification.flags) if e.verification else 0,
            "Source File": e.source_filename,
        }
        for i, e in enumerate(results, start=1)
    ])

    fig = px.bar(
        df,
        x="Fit Score",
        y="Candidate",
        orientation="h",
        color="Fit Score",
        color_continuous_scale=["#E11D48", "#D97706", "#0284C7", "#059669"],
        range_x=[0, 110],
        text="Fit Score",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside", textfont=dict(color="#0F172A", size=12))
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        yaxis=dict(autorange="reversed", gridcolor="#E2E8F0"),
        xaxis=dict(gridcolor="#E2E8F0"),
        height=max(260, len(df) * 56),
        margin=dict(l=15, r=35, t=15, b=15),
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    def _style_verdict(val: str):
        if "Strong" in val:
            return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
        if "Partial" in val:
            return "background-color: #FEF3C7; color: #92400E; font-weight: 700;"
        if "Insufficient" in val:
            return "background-color: #CFFAFE; color: #155E75; font-weight: 700;"
        return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"

    styled_df = df.style.map(_style_verdict, subset=["Verdict"])

    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Fit Score": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
            "Evidence Coverage (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
        },
    )