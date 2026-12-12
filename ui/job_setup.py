import streamlit as st
import pandas as pd
from core.document_loader import extract_text
from agents.document_agent import analyse_job_description
from models.job_description import JobCriterion

PALETTE = ["#4F46E5", "#0284C7", "#059669", "#D97706", "#E11D48", "#7C3AED", "#0D9488"]

def _render_weight_bar(df: pd.DataFrame):
    valid = df[df["Criterion"].astype(str).str.strip() != ""].copy()
    total = float(valid["Weight (%)"].fillna(0).sum())
    if valid.empty or total <= 0:
        return

    segments = []
    legend_items = []
    for idx, (_, row) in enumerate(valid.iterrows()):
        w = float(row["Weight (%)"] or 0)
        if w <= 0:
            continue
        pct = (w / total) * 100.0
        color = PALETTE[idx % len(PALETTE)]
        name = str(row["Criterion"]).strip()
        label = f"{w:.0f}%" if pct >= 9 else ""
        segments.append(
            f'<div title="{name}: {w:.1f}%" style="width:{pct:.2f}%;background:{color};height:24px;'
            f'display:flex;align-items:center;justify-content:center;color:#FFFFFF;font-size:0.75rem;'
            f'font-weight:700;border-right:1px solid #FFFFFF;">{label}</div>'
        )
        legend_items.append(
            f'<span style="display:inline-flex;align-items:center;margin-right:14px;margin-top:6px;'
            f'font-size:0.8rem;color:#334155;font-weight:600;">'
            f'<span style="width:10px;height:10px;border-radius:3px;background:{color};'
            f'display:inline-block;margin-right:6px;"></span>{name} ({w:.0f}%)</span>'
        )

    st.markdown(
        f"""
        <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:10px;padding:12px 14px;margin:8px 0 12px 0;">
            <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#64748B;margin-bottom:8px;">
                Weight Distribution
            </div>
            <div style="display:flex;width:100%;border-radius:6px;overflow:hidden;background:#F1F5F9;">
                {''.join(segments)}
            </div>
            <div style="display:flex;flex-wrap:wrap;margin-top:4px;">
                {''.join(legend_items)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_job_setup():
    col_in, col_rubric = st.columns([1, 1.45], gap="large")

    with col_in:
        with st.container(border=True):
            st.markdown("#### Source Job Description")
            pasted = st.text_area(
                "Paste Job Description",
                value=st.session_state.get("job_text", ""),
                height=260,
                placeholder="Paste full job description here...",
            )
            file = st.file_uploader("Or upload JD file (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"], key="jd_uploader")
            if st.button("Extract Rubric with Gemini", icon=":material/auto_awesome:", type="primary", use_container_width=True):
                try:
                    text = pasted.strip() or (extract_text(file) if file else "")
                    if not text:
                        st.warning("Paste or upload a job description first.")
                    else:
                        with st.spinner("Extracting structured requirements..."):
                            jd = analyse_job_description(text)
                        st.session_state["job_text"] = text
                        st.session_state["job_requirements"] = jd
                        st.session_state["rubric_approved"] = False
                        st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    with col_rubric:
        jd = st.session_state.get("job_requirements")
        if not jd:
            st.info("Extracted criteria and editable weights will appear here.")
            return

        top_r1, top_r2 = st.columns([3.5, 1.2], vertical_alignment="bottom")
        jd.role_title = top_r1.text_input("Target Role Title", value=jd.role_title)
        if top_r2.button("Clear Rubric", icon=":material/delete:", use_container_width=True):
            st.session_state.pop("job_requirements", None)
            st.session_state["rubric_approved"] = False
            st.rerun()

        if jd.summary:
            st.caption(jd.summary)

        rows = [
            {
                "Criterion": c.name,
                "Description": c.description,
                "Weight (%)": float(c.weight),
                "Mandatory": c.mandatory,
            }
            for c in jd.criteria
        ]
        edited_df = st.data_editor(
            pd.DataFrame(rows),
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Criterion": st.column_config.TextColumn(width="medium", required=True),
                "Description": st.column_config.TextColumn(width="large"),
                "Weight (%)": st.column_config.NumberColumn(min_value=0.0, max_value=100.0, step=5.0, format="%.0f%%"),
                "Mandatory": st.column_config.CheckboxColumn(width="small"),
            },
        )

        _render_weight_bar(edited_df)

        total_weight = float(edited_df["Weight (%)"].fillna(0).sum()) if not edited_df.empty else 0.0
        w_col1, w_col2 = st.columns([2.5, 1.5], vertical_alignment="center")
        if abs(total_weight - 100.0) < 0.01:
            w_col1.success(f"Total Weight: **{total_weight:.0f}%** (Balanced)")
        else:
            w_col1.warning(f"Total Weight: **{total_weight:.1f}%** (Will auto-normalize to 100%)")

        if w_col2.button("Auto-Balance 100%", icon=":material/balance:", use_container_width=True, disabled=total_weight <= 0):
            balanced = []
            for _, row in edited_df.iterrows():
                name = str(row["Criterion"]).strip()
                if name:
                    w = float(row.get("Weight (%)", 0) or 0)
                    balanced.append(
                        JobCriterion(
                            name=name,
                            description=str(row.get("Description", "")),
                            weight=round((w / total_weight) * 100.0, 1),
                            mandatory=bool(row.get("Mandatory", False)),
                        )
                    )
            jd.criteria = balanced
            st.session_state["job_requirements"] = jd
            st.rerun()

        b1, b2 = st.columns(2)
        if b1.button("Save & Approve Rubric", icon=":material/check_circle:", type="primary", use_container_width=True):
            updated_criteria = []
            for _, row in edited_df.iterrows():
                if str(row["Criterion"]).strip():
                    updated_criteria.append(
                        JobCriterion(
                            name=str(row["Criterion"]).strip(),
                            description=str(row.get("Description", "")),
                            weight=float(row.get("Weight (%)", 0) or 0),
                            mandatory=bool(row.get("Mandatory", False)),
                        )
                    )
            jd.criteria = updated_criteria
            st.session_state["job_requirements"] = jd
            st.session_state["rubric_approved"] = True
            st.rerun()

        if st.session_state.get("rubric_approved"):
            b2.success("✓ Rubric Locked & Approved")