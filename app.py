import plotly.graph_objects as go
import streamlit as st

from utils.gemini_analyzer import analyze_resume
from utils.job_matcher import compare_resume_to_job
from utils.pdf_parser import extract_text_from_pdf


ICON_FILE = "\U0001f4c4"
ICON_CHART = "\U0001f4ca"
ICON_TARGET = "\U0001f3af"
ICON_SPARK = "\u2728"
ICON_CHECK = "\u2705"
ICON_WARN = "\u26a0\ufe0f"
ICON_ROCKET = "\U0001f680"
ICON_BRAIN = "\U0001f9e0"
ICON_SEARCH = "\U0001f50d"
ICON_DOWNLOAD = "\U0001f4e5"
ICON_GAP = "\U0001f9e9"
ICON_FOOTER = "\U0001f3c6"


st.set_page_config(
    page_title="AI Resume Coach",
    page_icon=ICON_FILE,
    layout="wide",
    initial_sidebar_state="collapsed",
)


def inject_styles():
    """Add lightweight CSS for a modern SaaS-style Streamlit interface."""
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(59, 130, 246, 0.22), transparent 32%),
                linear-gradient(180deg, #0f172a 0%, #111827 100%);
            color: #ffffff;
        }

        .block-container {
            padding-top: 1rem;
            padding-bottom: 3rem;
            max-width: 1240px;
        }

        h1, h2, h3, h4, h5, h6, p, li, label, span {
            color: #ffffff;
        }

        div[data-testid="stMarkdownContainer"],
        div[data-testid="stCaptionContainer"],
        div[data-testid="stWidgetLabel"],
        div[data-testid="stWidgetLabel"] p {
            color: #ffffff;
        }

        .stCaptionContainer,
        .stMarkdown,
        small {
            color: #cbd5e1;
        }

        .hero {
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 20px;
            padding: 0.95rem 1.2rem;
            margin-bottom: 0.7rem;
            background:
                linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(30, 64, 175, 0.92)),
                linear-gradient(135deg, #0f172a, #1d4ed8);
            box-shadow: 0 22px 55px rgba(0, 0, 0, 0.3);
        }

        .hero-kicker {
            color: #93c5fd;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.2rem;
        }

        .hero h1 {
            color: #ffffff;
            font-size: 1.65rem;
            line-height: 1.05;
            margin: 0 0 0.3rem 0;
        }

        .hero p {
            color: #dbeafe;
            font-size: 0.9rem;
            max-width: 760px;
            margin: 0;
        }

        .hero-stats {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.5rem;
            margin-top: 0.65rem;
        }

        .hero-stat {
            border: 1px solid rgba(219, 234, 254, 0.22);
            border-radius: 12px;
            padding: 0.46rem 0.65rem;
            background: rgba(255, 255, 255, 0.08);
        }

        .hero-stat strong {
            display: block;
            color: #ffffff;
            font-size: 0.95rem;
        }

        .hero-stat span {
            color: #bfdbfe;
            font-size: 0.74rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            background: #1e293b;
            box-shadow: 0 14px 35px rgba(0, 0, 0, 0.18);
        }

        div[data-testid="stMetricLabel"] {
            font-weight: 700;
            color: #cbd5e1;
        }

        div[data-testid="stMetricValue"] {
            color: #ffffff;
        }

        div[data-testid="stMetricDelta"] {
            color: #93c5fd;
        }

        .section-card {
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 18px;
            padding: 1rem 1.15rem;
            background: #1e293b;
            box-shadow: 0 14px 35px rgba(0, 0, 0, 0.16);
            margin-bottom: 1rem;
        }

        .section-title {
            font-size: 1.05rem;
            font-weight: 800;
            color: #ffffff;
            margin-bottom: 0.45rem;
        }

        .muted {
            color: #cbd5e1;
            font-size: 0.94rem;
        }

        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.5rem;
        }

        .pill {
            border-radius: 999px;
            padding: 0.35rem 0.65rem;
            font-size: 0.85rem;
            font-weight: 700;
            background: rgba(59, 130, 246, 0.18);
            color: #bfdbfe;
            border: 1px solid rgba(59, 130, 246, 0.34);
        }

        .pill.warn {
            background: rgba(245, 158, 11, 0.18);
            color: #fde68a;
            border-color: rgba(245, 158, 11, 0.38);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.35rem;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 999px;
            padding: 0.55rem 1rem;
            background: #1e293b;
            border: 1px solid rgba(148, 163, 184, 0.28);
            color: #cbd5e1;
        }

        .stTabs [aria-selected="true"] {
            background: #3b82f6;
            color: #ffffff;
        }

        .stSelectbox label,
        .stFileUploader label,
        .stTextArea label,
        .stButton button,
        .stDownloadButton button {
            color: #ffffff;
            font-weight: 700;
        }

        .stSelectbox div[data-baseweb="select"] > div,
        .stTextArea textarea,
        .stFileUploader section {
            background-color: #1e293b;
            color: #ffffff;
            border-color: rgba(148, 163, 184, 0.45);
        }

        .stTextArea textarea::placeholder {
            color: #cbd5e1;
            opacity: 1;
        }

        .stFileUploader section div,
        .stFileUploader section span,
        .stFileUploader section small {
            color: #cbd5e1;
        }

        .stButton button,
        .stDownloadButton button {
            background: #3b82f6;
            border: 1px solid #60a5fa;
            color: #ffffff;
            border-radius: 12px;
        }

        .stAlert {
            background: #1e293b;
            color: #ffffff;
            border-color: rgba(148, 163, 184, 0.35);
        }

        .streamlit-expanderHeader,
        div[data-testid="stExpander"] {
            background: #1e293b;
            color: #ffffff;
            border-color: rgba(148, 163, 184, 0.28);
        }

        .footer {
            border-top: 1px solid rgba(148, 163, 184, 0.28);
            margin-top: 2rem;
            padding: 1rem 0 0.25rem 0;
            color: #cbd5e1;
            text-align: center;
            font-size: 0.9rem;
        }

        .footer strong {
            color: #ffffff;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_hero():
    """Render the top hero section."""
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">{ICON_SPARK} Hackathon-ready resume intelligence</div>
            <h1>AI Resume Coach</h1>
            <p>
                Upload a resume, target a role, compare it with a job description,
                and turn the result into a polished action plan.
            </p>
            <div class="hero-stats">
                <div class="hero-stat"><strong>ATS</strong><span>Readiness scoring</span></div>
                <div class="hero-stat"><strong>Skills</strong><span>Match and gap charts</span></div>
                <div class="hero-stat"><strong>Report</strong><span>Downloadable action plan</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_list(items):
    """Display a clean bullet list in Streamlit."""
    for item in items:
        st.markdown(f"- {item}")


def show_pills(items, kind="default"):
    """Display a compact row of keyword pills."""
    class_name = "pill warn" if kind == "warn" else "pill"
    pills = "".join(f'<span class="{class_name}">{item}</span>' for item in items)
    st.markdown(f'<div class="pill-row">{pills}</div>', unsafe_allow_html=True)


def build_resume_report(analysis, target_role):
    """Create a plain text report from the resume analysis results."""
    report_lines = [
        "AI Resume Coach Report",
        "======================",
        "",
        f"Target Role: {target_role}",
        f"ATS Score: {analysis['ats_score']}/100",
        "",
        "Strengths:",
        *_format_bullets(analysis["strengths"]),
        "",
        "Weaknesses:",
        *_format_bullets(analysis["weaknesses"]),
        "",
        "Missing Skills:",
        *_format_bullets(analysis["missing_skills"]),
        "",
        "Suggestions:",
        *_format_bullets(analysis["suggestions"]),
        "",
        "Interview Questions:",
        *_format_numbered_items(analysis["interview_questions"]),
    ]

    return "\n".join(report_lines)


def _format_bullets(items):
    """Format a list of text items for the downloadable report."""
    return [f"- {item}" for item in items]


def _format_numbered_items(items):
    """Format a list of text items as a numbered list for the report."""
    return [f"{number}. {item}" for number, item in enumerate(items, start=1)]


def get_readiness_label(score):
    """Convert an ATS score into a simple readiness label."""
    if score >= 80:
        return "Excellent"
    if score >= 65:
        return "Competitive"
    if score >= 45:
        return "Needs Focus"
    return "Early Draft"


def plot_theme(chart):
    """Apply a shared Plotly theme that matches the app UI."""
    chart.update_layout(
        height=360,
        margin={"l": 18, "r": 18, "t": 46, "b": 18},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Arial", "size": 13, "color": "#ffffff"},
        hoverlabel={"bgcolor": "#0f172a", "font_color": "#ffffff"},
    )
    chart.update_xaxes(color="#cbd5e1", gridcolor="rgba(203,213,225,0.18)")
    chart.update_yaxes(color="#cbd5e1", gridcolor="rgba(203,213,225,0.18)")
    return chart


def build_ats_gauge(analysis):
    """Create an interactive ATS gauge chart."""
    score = analysis["ats_score"]
    chart = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100", "font": {"size": 42, "color": "#ffffff"}},
            title={"text": "ATS Readiness", "font": {"size": 18, "color": "#ffffff"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#cbd5e1"},
                "bar": {"color": "#3b82f6", "thickness": 0.22},
                "bgcolor": "#1e293b",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 45], "color": "rgba(239, 68, 68, 0.35)"},
                    {"range": [45, 70], "color": "rgba(245, 158, 11, 0.35)"},
                    {"range": [70, 100], "color": "rgba(34, 197, 94, 0.35)"},
                ],
                "threshold": {
                    "line": {"color": "#ffffff", "width": 4},
                    "thickness": 0.8,
                    "value": score,
                },
            },
        )
    )
    return plot_theme(chart)


def build_skill_donut(analysis):
    """Create an interactive donut chart for matched and missing skills."""
    chart = go.Figure(
        go.Pie(
            labels=["Matching Skills", "Missing Skills"],
            values=[analysis["matching_skill_count"], analysis["missing_skill_count"]],
            hole=0.62,
            marker={"colors": ["#0f9f8f", "#f59e0b"]},
            hovertemplate="%{label}: %{value}<extra></extra>",
        )
    )
    chart.update_layout(title="Skill Match Mix", showlegend=True)
    return plot_theme(chart)


def build_missing_skill_bar(analysis):
    """Create a horizontal bar chart for missing skills."""
    missing_skills = [
        skill
        for skill in analysis["missing_skills"]
        if not skill.startswith("No major role keywords")
    ]

    if not missing_skills:
        missing_skills = ["No major gaps"]
        values = [1]
        colors = ["#0f9f8f"]
    else:
        values = list(range(len(missing_skills), 0, -1))
        colors = ["#f59e0b"] * len(missing_skills)

    chart = go.Figure(
        go.Bar(
            x=values,
            y=missing_skills,
            orientation="h",
            marker_color=colors,
            hovertemplate="%{y}<extra></extra>",
        )
    )
    chart.update_layout(title="Missing Skill Priority", xaxis_title="", yaxis_title="")
    chart.update_xaxes(showticklabels=False, showgrid=False)
    return plot_theme(chart)


def build_job_match_chart(match_result):
    """Create a compact chart for job description keyword results."""
    chart = go.Figure(
        go.Bar(
            x=["Matching Keywords", "Missing Keywords"],
            y=[
                len(match_result["matching_keywords"]),
                len(match_result["missing_keywords"]),
            ],
            marker_color=["#0f9f8f", "#f59e0b"],
            text=[
                len(match_result["matching_keywords"]),
                len(match_result["missing_keywords"]),
            ],
            textposition="outside",
            hovertemplate="%{x}: %{y}<extra></extra>",
        )
    )
    chart.update_layout(title="Job Keyword Coverage", yaxis_title="Keywords")
    chart.update_yaxes(gridcolor="rgba(148,163,184,0.25)", rangemode="tozero")
    return plot_theme(chart)


def show_empty_state(message):
    """Show a friendly empty state inside tabs before analysis exists."""
    st.info(message)


def show_score_cards(analysis, target_role):
    """Render the top metric cards."""
    score = analysis["ats_score"]
    matched = analysis["matching_skill_count"]
    missing = analysis["missing_skill_count"]

    score_column, role_column, match_column, gap_column = st.columns(4)

    with score_column:
        st.metric("ATS Score", f"{score}/100", get_readiness_label(score))

    with role_column:
        st.metric("Target Role", target_role)

    with match_column:
        st.metric("Matching Skills", matched)

    with gap_column:
        st.metric("Missing Skills", missing)


def show_dashboard_tab(analysis, target_role, match_result):
    """Render the main dashboard tab."""
    if not analysis:
        show_empty_state("Upload a PDF and click Analyze Resume to unlock the dashboard.")
        return

    st.subheader(f"{ICON_CHART} Dashboard Overview")
    show_score_cards(analysis, target_role)

    gauge_column, chart_column = st.columns([1.05, 1])

    with gauge_column:
        st.metric(
            "ATS Readiness",
            f"{analysis['ats_score']}/100",
            get_readiness_label(analysis["ats_score"]),
        )
        st.progress(analysis["ats_score"] / 100)

    with chart_column:
        st.metric("Matching Skills", analysis["matching_skill_count"])
        st.metric("Missing Skills", analysis["missing_skill_count"])

    summary_column, action_column = st.columns([1.2, 1])

    with summary_column:
        st.markdown(
            f'<div class="section-card"><div class="section-title">{ICON_FILE} Resume Summary</div>'
            f'<div class="muted">{analysis["summary"]}</div></div>',
            unsafe_allow_html=True,
        )

    with action_column:
        st.markdown(
            f'<div class="section-card"><div class="section-title">{ICON_ROCKET} Next Best Moves</div></div>',
            unsafe_allow_html=True,
        )
        show_list(analysis["suggestions"][:3])

    if match_result:
        st.subheader(f"{ICON_TARGET} Latest Job Match")
        st.metric("Job Description Match", f"{match_result['match_score']}%")
        st.progress(match_result["match_score"] / 100)


def show_ats_tab(analysis, target_role):
    """Render ATS analysis details."""
    if not analysis:
        show_empty_state("Run Analyze Resume to view ATS analysis.")
        return

    st.subheader(f"{ICON_TARGET} ATS Analysis")
    show_score_cards(analysis, target_role)
    st.metric(
        "ATS Readiness",
        f"{analysis['ats_score']}/100",
        get_readiness_label(analysis["ats_score"]),
    )
    st.caption(analysis["score_note"])

    strength_column, weakness_column = st.columns(2)

    with strength_column:
        st.subheader(f"{ICON_CHECK} Strengths")
        show_list(analysis["strengths"])

    with weakness_column:
        st.subheader(f"{ICON_WARN} Weaknesses")
        show_list(analysis["weaknesses"])

    report_text = build_resume_report(analysis, target_role)
    st.download_button(
        label=f"{ICON_DOWNLOAD} Download Report",
        data=report_text,
        file_name="resume_analysis_report.txt",
        mime="text/plain",
        use_container_width=True,
    )


def show_skill_gap_tab(analysis):
    """Render skill matching and missing skill charts."""
    if not analysis:
        show_empty_state("Run Analyze Resume to see matching and missing skills.")
        return

    st.subheader(f"{ICON_GAP} Skill Gap")
    chart_column, missing_chart_column = st.columns(2)

    with chart_column:
        st.metric("Matching Skills", analysis["matching_skill_count"])
        st.progress(
            analysis["matching_skill_count"]
            / max(analysis["matching_skill_count"] + analysis["missing_skill_count"], 1)
        )

    with missing_chart_column:
        st.metric("Missing Skills", analysis["missing_skill_count"])
        st.progress(
            analysis["missing_skill_count"]
            / max(analysis["matching_skill_count"] + analysis["missing_skill_count"], 1)
        )

    matched_column, missing_column = st.columns(2)

    with matched_column:
        st.subheader(f"{ICON_CHECK} Matching Skills")
        show_pills(analysis["matching_skills"])

    with missing_column:
        st.subheader(f"{ICON_WARN} Missing Skills")
        show_pills(analysis["missing_skills"], kind="warn")

    st.subheader(f"{ICON_ROCKET} Improvement Suggestions")
    show_list(analysis["suggestions"])


def show_job_match_tab(resume_text, job_description, match_result):
    """Render job description matching workflow and results."""
    st.subheader(f"{ICON_SEARCH} Job Description Match")
    st.caption("Paste a job description above, then compare it with the uploaded resume.")

    if st.button("Run Job Match", use_container_width=True):
        with st.spinner("Scanning resume against the job description..."):
            match_result = compare_resume_to_job(resume_text, job_description)
            st.session_state["job_match_result"] = match_result

    match_result = st.session_state.get("job_match_result", match_result)

    if not match_result:
        show_empty_state("Run Job Match to see keyword coverage, missing keywords, and suggestions.")
        return

    score_column, keyword_column, missing_column = st.columns(3)

    with score_column:
        st.metric("Match Score", f"{match_result['match_score']}%")
        st.progress(match_result["match_score"] / 100)

    with keyword_column:
        st.metric("Matching Keywords", len(match_result["matching_keywords"]))

    with missing_column:
        st.metric("Missing Keywords", len(match_result["missing_keywords"]))

    st.progress(match_result["match_score"] / 100)

    matched_column, gaps_column = st.columns(2)

    with matched_column:
        st.subheader(f"{ICON_CHECK} Matching Keywords")
        if match_result["matching_keywords"]:
            show_pills(match_result["matching_keywords"])
        else:
            st.warning("No strong keyword matches found yet.")

    with gaps_column:
        st.subheader(f"{ICON_WARN} Missing Keywords")
        if match_result["missing_keywords"]:
            show_pills(match_result["missing_keywords"], kind="warn")
        else:
            st.success("No important job keywords appear to be missing.")

    st.subheader(f"{ICON_ROCKET} Suggestions")
    show_list(match_result["suggestions"])


def show_interview_tab(analysis):
    """Render interview preparation questions."""
    if not analysis:
        show_empty_state("Run Analyze Resume to generate interview preparation questions.")
        return

    st.subheader(f"{ICON_BRAIN} Interview Prep")
    st.caption("Practice concise answers using projects, metrics, and role-specific examples.")

    for number, question in enumerate(analysis["interview_questions"], start=1):
        with st.expander(f"Question {number}: {question}", expanded=number <= 2):
            st.write(
                "Use the STAR format: situation, task, action, and result. "
                "Add a metric or concrete outcome when possible."
            )


def show_footer():
    """Render a compact project footer."""
    st.markdown(
        f"""
        <div class="footer">
            <strong>{ICON_FOOTER} AI Resume Coach</strong> · Built for hackathon demos ·
            Resume intelligence dashboard with ATS scoring, skill gaps, job matching, and interview prep
        </div>
        """,
        unsafe_allow_html=True,
    )


def extract_resume(uploaded_file):
    """Extract resume text and keep it in session state."""
    if uploaded_file is None:
        return ""

    try:
        resume_text = extract_text_from_pdf(uploaded_file)
    except Exception as error:
        st.error(f"Could not read the uploaded PDF: {error}")
        return ""

    st.session_state["resume_text"] = resume_text
    return resume_text


inject_styles()
show_hero()

input_column, job_column = st.columns([0.9, 1.1])

with input_column:
    target_role = st.selectbox(
        "Target role",
        [
            "Software Engineer",
            "Data Analyst",
            "Data Scientist",
            "AI Engineer",
            "Product Manager",
        ],
    )
    uploaded_file = st.file_uploader("Resume PDF", type=["pdf"])

with job_column:
    job_description = st.text_area(
        "Job description",
        height=190,
        placeholder="Paste the full job description here to compare it with your resume.",
    )

resume_text = extract_resume(uploaded_file)

if uploaded_file is not None and resume_text:
    st.success("Resume uploaded and parsed successfully.")

    with st.expander(f"{ICON_FILE} Extracted Resume Text Preview", expanded=False):
        st.text_area("Preview", resume_text[:1400], height=220)

    action_column, helper_column = st.columns([0.42, 0.58])

    with action_column:
        if st.button(f"{ICON_SPARK} Analyze Resume", use_container_width=True):
            with st.spinner("Building your ATS dashboard..."):
                analysis = analyze_resume(resume_text, target_role)
                st.session_state["resume_analysis"] = analysis
                st.session_state["analysis_target_role"] = target_role

            if analysis["ats_score"] > 80:
                st.balloons()

    with helper_column:
        st.info("Tip: add the job description before running Job Match for the best skill-gap view.")

elif uploaded_file is None:
    st.info("Upload a resume PDF to begin.")
else:
    st.warning("No text could be extracted from this PDF.")

analysis = st.session_state.get("resume_analysis")
analysis_target_role = st.session_state.get("analysis_target_role", target_role)
match_result = st.session_state.get("job_match_result")

dashboard_tab, ats_tab, skill_tab, job_tab, interview_tab = st.tabs(
    [
        f"{ICON_CHART} Dashboard",
        f"{ICON_TARGET} ATS Analysis",
        f"{ICON_GAP} Skill Gap",
        f"{ICON_SEARCH} Job Match",
        f"{ICON_BRAIN} Interview Prep",
    ]
)

with dashboard_tab:
    show_dashboard_tab(analysis, analysis_target_role, match_result)

with ats_tab:
    show_ats_tab(analysis, analysis_target_role)

with skill_tab:
    show_skill_gap_tab(analysis)

with job_tab:
    if resume_text:
        try:
            show_job_match_tab(resume_text, job_description, match_result)
        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Something went wrong while matching the job description: {error}")
    else:
        show_empty_state("Upload a readable resume before running Job Match.")

with interview_tab:
    show_interview_tab(analysis)

show_footer()
