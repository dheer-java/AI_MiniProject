"""Streamlit Chat UI for the Risk Analysis AI Agent."""
import asyncio
import streamlit as st

# Page config — MUST be the first Streamlit call
st.set_page_config(
    page_title="Risk Analysis AI Agent",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from agent import chat
from models import OverallRiskLevel, RiskAssessment, SeverityLevel

# Custom CSS — dark, premium theme
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Page background ── */
    .stApp {
        background: linear-gradient(135deg, #0a0e1a 0%, #0d1225 50%, #0a0e1a 100%);
        color: #e2e8f0;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1629 0%, #0a0e1a 100%);
        border-right: 1px solid rgba(99, 179, 237, 0.15);
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #63b3ed;
    }

    /* ── Chat messages ── */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        margin-bottom: 8px;
        padding: 12px;
        backdrop-filter: blur(10px);
    }

    /* ── Chat input ── */
    [data-testid="stChatInput"] textarea {
        background: rgba(15, 22, 41, 0.9) !important;
        border: 1px solid rgba(99, 179, 237, 0.4) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
    }
    [data-testid="stChatInput"] textarea:focus {
        border-color: #63b3ed !important;
        box-shadow: 0 0 0 2px rgba(99, 179, 237, 0.2) !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #1e3a5f, #2b6cb0);
        color: #fff;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #2b6cb0, #3182ce);
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(49, 130, 206, 0.4);
    }

    /* ── Risk report card ── */
    .risk-report {
        background: linear-gradient(135deg, rgba(15,22,41,0.95), rgba(10,14,26,0.95));
        border: 1px solid rgba(99, 179, 237, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
        backdrop-filter: blur(20px);
    }
    .risk-header {
        font-size: 1.4em;
        font-weight: 700;
        color: #63b3ed;
        margin-bottom: 4px;
    }
    .risk-badge {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 14px;
        text-align: center;
    }
    .metric-value {
        font-size: 2em;
        font-weight: 700;
        color: #63b3ed;
    }
    .metric-label {
        font-size: 0.8em;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .risk-factor-card {
        background: rgba(255,255,255,0.04);
        border-left: 3px solid;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        margin: 8px 0;
    }
    .finding-item {
        background: rgba(99,179,237,0.08);
        border-radius: 6px;
        padding: 8px 12px;
        margin: 4px 0;
        font-size: 0.9em;
        color: #cbd5e1;
    }
    .action-item {
        background: rgba(72,187,120,0.08);
        border-left: 2px solid #48bb78;
        border-radius: 0 6px 6px 0;
        padding: 8px 12px;
        margin: 4px 0;
        font-size: 0.9em;
        color: #cbd5e1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Severity → color mapping
SEVERITY_COLORS = {
    SeverityLevel.LOW: "#22c55e",
    SeverityLevel.MEDIUM: "#f59e0b",
    SeverityLevel.HIGH: "#f97316",
    SeverityLevel.CRITICAL: "#ef4444",
}

RISK_LEVEL_COLORS = {
    OverallRiskLevel.MINIMAL: "#22c55e",
    OverallRiskLevel.LOW: "#84cc16",
    OverallRiskLevel.MODERATE: "#f59e0b",
    OverallRiskLevel.HIGH: "#f97316",
    OverallRiskLevel.SEVERE: "#ef4444",
    OverallRiskLevel.CRITICAL: "#dc2626",
}

# Session state initialisation
if "messages" not in st.session_state:
    st.session_state.messages = []           # list[dict] for display
if "history" not in st.session_state:
    st.session_state.history = []            # PydanticAI message history
if "assessments" not in st.session_state:
    st.session_state.assessments = []        # list[RiskAssessment]

# Sidebar
with st.sidebar:
    st.markdown("# 🛡️ Risk Analysis Agent")
    st.markdown("---")
    st.markdown(
        """
        **Powered by:**
        - 🤖 [PydanticAI](https://ai.pydantic.dev)
        - 🦙 Ollama (llama3.2:3b)
        - 📊 Streamlit
        """
    )
    st.markdown("---")
    st.markdown("### How to use")
    st.markdown(
        """
        1. Describe your risk scenario in the chat
        2. Answer the agent's clarifying questions
        3. Receive a structured risk assessment report
        4. Ask follow-up questions anytime
        """
    )
    st.markdown("---")
    st.markdown("### Example scenarios")
    st.markdown(
        """
        - *"We're a Series A fintech startup launching in India"*
        - *"Our factory relies on a single supplier from China"*
        - *"We're planning a $5M expansion into the EU market"*
        - *"Our startup handles medical data with a small engineering team"*
        """
    )
    st.markdown("---")

    assessment_count = len(st.session_state.assessments)
    if assessment_count:
        st.markdown(f"📋 **{assessment_count}** assessment(s) this session")

    if st.button("🔄 New Analysis", use_container_width=True):
        st.session_state.messages = []
        st.session_state.history = []
        st.session_state.assessments = []
        st.rerun()

    st.markdown("---")
    st.markdown(
        "<small style='color:#475569'>Risk assessments are AI-generated and should not replace professional advice.</small>",
        unsafe_allow_html=True,
    )

# Main chat area — header
st.markdown(
    """
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <h1 style="font-size:2.2em; font-weight:700; 
                   background: linear-gradient(135deg, #63b3ed, #b794f4);
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   margin-bottom: 6px;">
            🛡️ Risk Analysis AI Agent
        </h1>
        <p style="color:#94a3b8; font-size:1em; margin:0;">
            Describe a risk scenario and get a professional, structured risk assessment.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<hr style='border-color:rgba(99,179,237,0.2)'>", unsafe_allow_html=True)


# Helper: render a RiskAssessment as a rich report card
def render_assessment(assessment: RiskAssessment):
    level_color = RISK_LEVEL_COLORS.get(assessment.overall_risk_level, "#f59e0b")
    st.markdown('<div class="risk-report">', unsafe_allow_html=True)
    # Header row
    col_title, col_badge = st.columns([3, 1])
    with col_title:
        st.markdown(
            f'<div class="risk-header">📊 Risk Assessment: {assessment.subject}</div>',
            unsafe_allow_html=True,
        )
    with col_badge:
        st.markdown(
            f'<div style="text-align:right; padding-top:6px;">'
            f'<span class="risk-badge" style="background:{level_color}22; color:{level_color}; '
            f'border:1px solid {level_color}44;">{assessment.overall_risk_level.value}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Top metrics
    m1, m2, m3, m4 = st.columns(4)
    metrics = [
        (
            m1,
            f"{assessment.overall_risk_score:.1f}/10",
            "Overall Score",
            level_color,
        ),
        (
            m2,
            str(len(assessment.risk_factors)),
            "Risk Factors",
            "#63b3ed",
        ),
        (
            m3,
            assessment.primary_risk_category.value,
            "Primary Risk Area",
            "#b794f4",
        ),
        (
            m4,
            assessment.assessment_confidence.split()[0] if assessment.assessment_confidence else "Medium",
            "Confidence",
            "#f6ad55",
        ),
    ]
    for col, val, label, colour in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-value" style="color:{colour}">{val}</div>'
                f'<div class="metric-label">{label}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Executive summary
    st.markdown("#### 📝 Executive Summary")
    st.markdown(
        f'<div class="finding-item">{assessment.executive_summary}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Summary Table
    st.markdown("#### 📊 Risk Factor Summary Table")
    import pandas as pd
    
    table_data = []
    for rf in sorted(assessment.risk_factors, key=lambda x: x.risk_score, reverse=True):
        table_data.append({
            "Risk Factor": rf.name,
            "Category": rf.category.value,
            "Severity": rf.severity.value,
            "Likelihood": rf.likelihood.value,
            "Score": round(rf.risk_score, 1)
        })
    
    df = pd.DataFrame(table_data)
    st.dataframe(
        df,
        column_config={
            "Risk Factor": st.column_config.TextColumn(width="medium"),
            "Category": st.column_config.TextColumn(width="small"),
            "Severity": st.column_config.TextColumn(width="small"),
            "Likelihood": st.column_config.TextColumn(width="small"),
            "Score": st.column_config.NumberColumn(format="%.1f")
        },
        use_container_width=True,
        hide_index=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Risk factors details
    st.markdown("#### ⚠️ Detailed Risk Analysis")
    for rf in sorted(assessment.risk_factors, key=lambda x: x.risk_score, reverse=True):
        sev_color = SEVERITY_COLORS.get(rf.severity, "#f59e0b")
        with st.expander(
            f"{'🔴' if rf.severity == SeverityLevel.CRITICAL else '🟠' if rf.severity == SeverityLevel.HIGH else '🟡' if rf.severity == SeverityLevel.MEDIUM else '🟢'} "
            f"{rf.name} — Score: {rf.risk_score:.1f}"
        ):
            col_left, col_right = st.columns([2, 1])
            with col_left:
                st.markdown(f"**Description:** {rf.description}")
                st.markdown(f"**Category:** `{rf.category.value}`")
                st.markdown(f"**Likelihood:** {rf.likelihood.value}")
                st.markdown(f"**Residual Risk:** {rf.residual_risk}")
            with col_right:
                st.markdown("**Mitigation Strategies:**")
                for strategy in rf.mitigation_strategies:
                    st.markdown(
                        f'<div class="action-item">✓ {strategy}</div>',
                        unsafe_allow_html=True,
                    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Key findings & recommendations side by side
    col_findings, col_actions = st.columns(2)
    with col_findings:
        st.markdown("#### 🔍 Key Findings")
        for finding in assessment.key_findings:
            st.markdown(
                f'<div class="finding-item">• {finding}</div>',
                unsafe_allow_html=True,
            )

    with col_actions:
        st.markdown("#### ✅ Recommended Actions")
        for i, action in enumerate(assessment.recommended_actions, 1):
            st.markdown(
                f'<div class="action-item"><strong>{i}.</strong> {action}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Risk appetite
    st.markdown("#### 🎯 Risk Appetite Recommendation")
    st.info(assessment.risk_appetite_recommendation)

    st.markdown("</div>", unsafe_allow_html=True)

# Render existing chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🛡️"):
        st.markdown(msg["content"])
        if msg.get("assessment"):
            render_assessment(msg["assessment"])

# Welcome message (only on first load)
if not st.session_state.messages:
    with st.chat_message("assistant", avatar="🛡️"):
        welcome = (
            "👋 Hello! I'm your **Risk Analysis AI Agent**.\n\n"
            "I can help you identify, assess, and develop mitigation strategies for risks across "
            "financial, operational, legal, market, technology, compliance, and other domains.\n\n"
            "**To get started**, tell me about the scenario you'd like to analyse. For example:\n"
            "- *What is being assessed?* (company, project, investment, system)\n"
            "- *What's the industry and scale?*\n"
            "- *What concerns do you already have?*\n\n"
            "I'll ask a few targeted questions and then produce a comprehensive risk report. "
            "What would you like to analyse today? 🔍"
        )
        st.markdown(welcome)

# Chat input & agent response
if prompt := st.chat_input("Describe your risk scenario or ask a question…"):
    # Display user message
    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Call the agent
    with st.chat_message("assistant", avatar="🛡️"):
        with st.spinner("Analysing…"):
            try:
                response_text, assessment, updated_history = asyncio.run(
                    chat(prompt, st.session_state.history)
                )
            except Exception as e:
                err_msg = str(e)
                if "connect" in err_msg.lower() or "refused" in err_msg.lower():
                    response_text = (
                        "⚠️ **Cannot connect to Ollama.**\n\n"
                        "Please make sure Ollama is running:\n"
                        "```\nollama serve\n```\n"
                        "And that the model is pulled:\n"
                        "```\nollama pull llama3.2:3b\n```"
                    )
                else:
                    response_text = f"⚠️ An error occurred: `{err_msg}`"
                assessment = None
                updated_history = st.session_state.history

        st.markdown(response_text)
        if assessment:
            render_assessment(assessment)
            st.session_state.assessments.append(assessment)

    # Persist
    st.session_state.messages.append(
        {"role": "assistant", "content": response_text, "assessment": assessment}
    )
    st.session_state.history = updated_history
