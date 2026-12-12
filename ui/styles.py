import streamlit as st

def inject_custom_css():
    st.markdown("""
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1260px;
        }
        /* Bright Vibrant Header Banner */
        .page-header {
            background: linear-gradient(120deg, #EEF2FF 0%, #E0E7FF 50%, #ECFEFF 100%);
            border: 1px solid #C7D2FE;
            border-radius: 14px;
            padding: 1.25rem 1.6rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 16px rgba(79, 70, 229, 0.08);
        }
        .page-header h1 {
            font-size: 1.6rem;
            font-weight: 800;
            margin: 0;
            color: #1E1B4B;
            letter-spacing: -0.02em;
        }
        .page-header p {
            font-size: 0.92rem;
            color: #4338CA;
            margin: 0.25rem 0 0 0;
            font-weight: 500;
        }
        /* Elevated White KPI Cards with Vibrant Top Border */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid var(--accent, #4F46E5);
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .kpi-label {
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748B;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.1;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: var(--accent, #4F46E5);
            margin-top: 4px;
            font-weight: 700;
        }
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        /* Vibrant High-Contrast Status Pills */
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }
        .badge-green { background: #D1FAE5; color: #065F46; border: 1px solid #6EE7B7; }
        .badge-amber { background: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
        .badge-cyan  { background: #CFFAFE; color: #155E75; border: 1px solid #67E8F9; }
        .badge-red   { background: #FFE4E6; color: #9F1239; border: 1px solid #FDA4AF; }
        /* Bright Evidence Quote Callout */
        .evidence-quote {
            border-left: 4px solid #0284C7;
            background: #F0F9FF;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            font-size: 0.9rem;
            color: #0C4A6E;
            margin: 10px 0;
        }
        /* Primary Action Buttons */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #4F46E5 0%, #6366F1 100%);
            border: none;
            color: #FFFFFF;
            font-weight: 700;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25);
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #4338CA 0%, #4F46E5 100%);
        }
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
        }
    </style>
    """, unsafe_allow_html=True)

def render_header(title: str, subtitle: str):
    st.markdown(f"""
    <div class="page-header">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_kpi(label: str, value: str, subtext: str = "", accent: str = "#4F46E5"):
    st.markdown(f"""
    <div class="kpi-card" style="--accent: {accent};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{subtext}</div>
    </div>
    """, unsafe_allow_html=True)

def status_badge(status: str) -> str:
    mapping = {
        "Demonstrated": ("badge-green", "✓ Demonstrated"),
        "Partially demonstrated": ("badge-amber", "◐ Partially Demonstrated"),
        "Not evidenced": ("badge-cyan", "◌ Not Evidenced"),
        "Contradicted/unmet": ("badge-red", "✕ Contradicted / Unmet"),
    }
    cls, label = mapping.get(status, ("badge-cyan", status))
    return f'<span class="badge {cls}">{label}</span>'