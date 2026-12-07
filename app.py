import json
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.database import init_db, save_scan, get_recent_scans
from backend.risk_engine import assess_risk, mask_identifier
from backend.breach_checker import check_email_breaches


# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="PRIVACY GUARD | Digital Privacy Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ------------------------------------------------------------
# CUSTOM DESIGN SYSTEM
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #07111f;
        --panel: #0d1b2a;
        --panel-2: #102338;
        --line: rgba(148, 182, 210, .16);
        --text: #edf5fb;
        --muted: #8fa7bb;
        --teal: #42e0c1;
        --blue: #68a9ff;
        --orange: #ffbd69;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 80% 0%, rgba(34, 117, 145, .18), transparent 32%),
            radial-gradient(ellipse at 0% 35%, rgba(33, 91, 137, .12), transparent 35%),
            var(--bg);
        color: var(--text);
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] { background: rgba(7, 17, 31, .75); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1a2a 0%, #081421 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.1rem; }
    .block-container { max-width: 1260px; padding-top: 1.8rem; padding-bottom: 3rem; }

    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: var(--text) !important;
        letter-spacing: -.035em;
    }
    p, label, .stMarkdown, [data-testid="stCaptionContainer"] { color: var(--text); }
    [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }

    .brand-lockup { display:flex; align-items:center; gap:12px; padding: 8px 4px 20px 4px; }
    .brand-mark {
        width: 43px; height: 43px; border-radius: 14px;
        display:flex; align-items:center; justify-content:center;
        background: linear-gradient(135deg, rgba(66,224,193,.23), rgba(104,169,255,.22));
        border: 1px solid rgba(66,224,193,.35); font-size: 22px;
        box-shadow: 0 8px 28px rgba(31,190,166,.12);
    }
    .brand-name { font: 700 17px 'Space Grotesk', sans-serif; letter-spacing: .12em; color: #f4fbff; }
    .brand-sub { font-size: 10px; color: #83a0b7; letter-spacing: .15em; margin-top: 2px; }

    .eyebrow {
        color: var(--teal); text-transform: uppercase; letter-spacing: .19em;
        font-size: 10px; font-weight: 700; margin-bottom: 8px;
    }
    .page-title { font: 700 34px 'Space Grotesk', sans-serif; color: var(--text); letter-spacing: -.045em; margin: 0; }
    .page-subtitle { color: var(--muted); font-size: 14px; margin-top: 8px; line-height: 1.6; }
    .hero {
        position: relative; overflow: hidden; padding: 30px 32px; border-radius: 22px;
        background: linear-gradient(115deg, rgba(17,48,67,.98), rgba(13,31,49,.96) 58%, rgba(15,58,66,.86));
        border: 1px solid rgba(91,202,190,.22); margin-bottom: 22px;
        box-shadow: 0 18px 55px rgba(0,0,0,.18);
    }
    .hero:after {
        content: ''; position:absolute; width:280px; height:280px; right:-75px; top:-130px;
        border-radius:50%; border:1px solid rgba(66,224,193,.17);
        box-shadow: 0 0 0 28px rgba(66,224,193,.035), 0 0 0 58px rgba(66,224,193,.025);
    }
    .hero-kicker { color: var(--teal); font-size: 10px; font-weight:700; letter-spacing:.2em; text-transform:uppercase; }
    .hero-title { color:#f4fbff; font:700 31px 'Space Grotesk',sans-serif; margin:10px 0 8px; letter-spacing:-.04em; }
    .hero-copy { color:#a9bfd0; font-size:13px; max-width:680px; line-height:1.7; }
    .hero-tag { display:inline-block; color:#9df5e5; border:1px solid rgba(66,224,193,.3); background:rgba(66,224,193,.08); padding:6px 11px; border-radius:100px; font-size:10px; letter-spacing:.08em; margin-top:16px; }

    .section-label { color:#8fa7bb; font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:.17em; margin: 18px 0 10px; }
    .panel {
        background: linear-gradient(145deg, rgba(16,35,56,.94), rgba(10,26,42,.96));
        border: 1px solid var(--line); border-radius: 17px; padding: 18px 20px;
    }
    .panel-title { font:600 15px 'Space Grotesk',sans-serif; color:#eff8ff; margin-bottom:5px; }
    .panel-copy { color:#91aabd; font-size:12px; line-height:1.6; }
    .mini-label { color:#88a2b8; font-size:10px; letter-spacing:.12em; text-transform:uppercase; }
    .mini-value { color:#f2f8fc; font:700 26px 'Space Grotesk',sans-serif; margin-top:7px; }
    .mini-note { color:#8fa7bb; font-size:11px; margin-top:3px; }
    .pill { display:inline-block; border-radius:99px; padding:5px 9px; font-size:10px; font-weight:700; letter-spacing:.08em; }
    .pill-teal { color:#9df5e5; background:rgba(66,224,193,.1); border:1px solid rgba(66,224,193,.22); }
    .pill-blue { color:#b9d7ff; background:rgba(104,169,255,.1); border:1px solid rgba(104,169,255,.22); }
    .pill-orange { color:#ffd49a; background:rgba(255,189,105,.1); border:1px solid rgba(255,189,105,.22); }
    .finding {
        padding: 11px 13px; margin: 7px 0; border:1px solid rgba(255,189,105,.16);
        background:rgba(255,189,105,.055); border-radius:10px; color:#e8d6bb; font-size:12px;
    }
    .recommendation {
        padding: 11px 13px; margin: 7px 0; border:1px solid rgba(66,224,193,.15);
        background:rgba(66,224,193,.05); border-radius:10px; color:#c5e9e2; font-size:12px;
    }
    .footer { color:#647f95; font-size:10px; text-align:center; padding:28px 0 4px; letter-spacing:.06em; }

    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(100deg, #42e0c1, #62c9d7) !important;
        color:#06202a !important; border:0 !important; border-radius:10px !important;
        font-weight:700 !important; padding:.62rem 1.05rem !important;
        box-shadow:0 7px 22px rgba(66,224,193,.15) !important;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover { filter:brightness(1.08); border:0 !important; }
    .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
        background:#0b1b2b !important; color:#eff8ff !important; border-color:rgba(143,167,187,.25) !important; border-radius:9px !important;
    }
    [data-testid="stWidgetLabel"] p { color:#c6d6e2 !important; font-size:12px !important; }
    .stCheckbox label { color:#c6d6e2 !important; }
    div[data-testid="stMetric"] {
        background:linear-gradient(145deg, rgba(16,35,56,.95), rgba(10,26,42,.98));
        border:1px solid var(--line); border-radius:15px; padding:15px 17px;
    }
    div[data-testid="stMetricLabel"] { color:#91aabd !important; }
    div[data-testid="stMetricValue"] { color:#eff8ff !important; font-family:'Space Grotesk',sans-serif; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
    hr { border-color:rgba(148,182,210,.13) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# REUSABLE UI HELPERS
# ------------------------------------------------------------
def page_header(kicker, title, subtitle):
    st.markdown(
        f"""
        <div style="margin-bottom:22px;">
            <div class="eyebrow">{kicker}</div>
            <div class="page-title">{title}</div>
            <div class="page-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_label(text):
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def footer():
    st.markdown(
        '<div class="footer">PRIVACY GUARD · DIGITAL PRIVACY INTELLIGENCE · MCA PROJECT PROTOTYPE</div>',
        unsafe_allow_html=True,
    )


def risk_pill(level):
    if level == "HIGH":
        return '<span class="pill pill-orange">HIGH RISK</span>'
    if level == "MEDIUM":
        return '<span class="pill pill-blue">MEDIUM RISK</span>'
    return '<span class="pill pill-teal">LOW RISK</span>'


# ------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------
st.sidebar.markdown(
    """
    <div class="brand-lockup">
        <div class="brand-mark">🛡️</div>
        <div>
            <div class="brand-name">PRIVACY GUARD</div>
            <div class="brand-sub">DIGITAL PRIVACY INTELLIGENCE</div>
        </div>
    </div>
    <div style="color:#718ba1;font-size:10px;letter-spacing:.16em;text-transform:uppercase;margin:4px 0 10px;">
        WORKSPACE
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigate",
    ["Overview", "New Assessment", "Scan History", "Project Details"],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div class="panel" style="padding:14px;">
        <div class="mini-label">Prototype status</div>
        <div style="color:#9df5e5;font-weight:700;font-size:13px;margin-top:6px;">● Core assessment active</div>
        <div class="panel-copy" style="margin-top:6px;">This version evaluates user-selected exposure indicators. It does not automatically crawl the web.</div>
    </div>
    <div style="color:#647f95;font-size:10px;line-height:1.6;margin:16px 3px 0;">
        Built with Python · Streamlit · SQLite
    </div>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# LOAD STORED SCANS
# ------------------------------------------------------------
scans = get_recent_scans()
scan_df = pd.DataFrame(scans) if scans else pd.DataFrame()


# ------------------------------------------------------------
# OVERVIEW PAGE
# ------------------------------------------------------------
if page == "Overview":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">PERSONAL DIGITAL SAFETY · CONTROL YOUR EXPOSURE</div>
            <div class="hero-title">See your digital footprint.<br>Understand your privacy risk.</div>
            <div class="hero-copy">
                Privacy Guard is a privacy-risk assessment prototype that helps users review
                publicly visible personal information, understand possible exposure indicators,
                and discover practical steps to improve their privacy.
            </div>
            <div class="hero-tag">RULE-BASED PRIVACY ASSESSMENT · PROTOTYPE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_header(
        "COMMAND CENTRE",
        "Privacy overview",
        "A quick view of assessments saved in this application.",
    )

    total_scans = len(scans)
    high_scans = sum(1 for item in scans if item.get("risk_level") == "HIGH")
    medium_scans = sum(1 for item in scans if item.get("risk_level") == "MEDIUM")
    average_score = round(sum(int(item.get("risk_score", 0)) for item in scans) / total_scans, 1) if total_scans else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("TOTAL ASSESSMENTS", total_scans, help="Number of saved scans in the local database")
    m2.metric("HIGH-RISK RESULTS", high_scans)
    m3.metric("MEDIUM-RISK RESULTS", medium_scans)
    m4.metric("AVERAGE RISK SCORE", f"{average_score}/100")

    section_label("ASSESSMENT INSIGHTS")
    left, right = st.columns([1.25, 1])

    with left:
        st.markdown('<div class="panel-title">Recent assessment activity</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-copy">Risk scores from the latest saved scans.</div>', unsafe_allow_html=True)
        if scans:
            trend_df = pd.DataFrame(scans).copy()
            trend_df["risk_score"] = pd.to_numeric(trend_df["risk_score"], errors="coerce").fillna(0)
            trend_df["created_at"] = pd.to_datetime(trend_df["created_at"], errors="coerce")
            trend_df = trend_df.sort_values("created_at")
            fig = px.area(
                trend_df,
                x="created_at",
                y="risk_score",
                markers=True,
                template="plotly_dark",
                labels={"created_at": "Assessment date", "risk_score": "Risk score"},
            )
            fig.update_traces(line_color="#42e0c1", fillcolor="rgba(66,224,193,.13)", marker_color="#8af4df")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=8, r=8, t=18, b=8), height=285,
                font=dict(color="#9bb2c5", family="DM Sans"),
                yaxis=dict(range=[0, 100], gridcolor="rgba(148,182,210,.12)"),
                xaxis=dict(gridcolor="rgba(148,182,210,.08)"),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown(
                '<div class="panel" style="margin-top:14px;text-align:center;padding:36px 16px;">'
                '<div style="font-size:28px;">◌</div><div class="panel-title">No assessment data yet</div>'
                '<div class="panel-copy">Complete your first privacy assessment to populate this chart.</div></div>',
                unsafe_allow_html=True,
            )

    with right:
        st.markdown('<div class="panel-title">Risk-level distribution</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-copy">Distribution of saved assessment results.</div>', unsafe_allow_html=True)
        if scans:
            counts = pd.DataFrame({"Risk level": ["LOW", "MEDIUM", "HIGH"]})
            counts["Count"] = counts["Risk level"].apply(lambda level: sum(1 for item in scans if item.get("risk_level") == level))
            counts = counts[counts["Count"] > 0]
            fig2 = px.pie(
                counts, names="Risk level", values="Count", hole=.68,
                color="Risk level",
                color_discrete_map={"LOW": "#42e0c1", "MEDIUM": "#68a9ff", "HIGH": "#ffbd69"},
                template="plotly_dark",
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=4, r=4, t=18, b=8), height=285,
                showlegend=True, legend=dict(orientation="h", y=-.08, x=.1),
                font=dict(color="#9bb2c5", family="DM Sans"),
            )
            fig2.update_traces(textposition="inside", textinfo="percent")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.markdown(
                '<div class="panel" style="margin-top:14px;text-align:center;padding:36px 16px;">'
                '<div style="font-size:28px;">◌</div><div class="panel-title">Awaiting first scan</div>'
                '<div class="panel-copy">Your risk distribution will appear here after an assessment.</div></div>',
                unsafe_allow_html=True,
            )

    section_label("HOW PRIVACY GUARD WORKS")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="panel"><div class="pill pill-teal">01 · REVIEW</div><div class="panel-title" style="margin-top:12px;">Review exposure</div><div class="panel-copy">The user indicates which personal details may be publicly visible.</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="panel"><div class="pill pill-blue">02 · ASSESS</div><div class="panel-title" style="margin-top:12px;">Calculate risk</div><div class="panel-copy">A rule-based engine applies weights and classifies the result.</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="panel"><div class="pill pill-orange">03 · IMPROVE</div><div class="panel-title" style="margin-top:12px;">Take action</div><div class="panel-copy">Practical recommendations help users review their privacy settings.</div></div>', unsafe_allow_html=True)


# ------------------------------------------------------------
# NEW ASSESSMENT PAGE
# ------------------------------------------------------------
elif page == "New Assessment":
    page_header(
        "EMAIL BREACH INTELLIGENCE",
        "Check an email for known data breaches",
        "Check whether the email appears in a breach dataset, then optionally assess other public exposure indicators.",
    )

    st.markdown(
        '<div class="panel" style="margin-bottom:18px;">'
        '<div class="pill pill-teal">CONSENT-BASED EXTERNAL LOOKUP</div>'
        '<div class="panel-title" style="margin-top:10px;">How the email check works</div>'
        '<div class="panel-copy">When you submit with consent, Privacy Guard sends the email address to the XposedOrNot public breach-check API over HTTPS. The provider checks its indexed breach records and returns matching breach names. Privacy Guard saves only a masked identifier and the result summary in your local SQLite database. Never enter passwords.</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.form("privacy_assessment_form", clear_on_submit=False):
        st.markdown("#### 01 / Email to check")
        col_a, col_b = st.columns(2)
        with col_a:
            email = st.text_input("Email address (required for breach lookup)", placeholder="name@example.com")
        with col_b:
            username = st.text_input("Social media username (optional)", placeholder="your_username")

        st.markdown("#### 02 / Permission and external lookup consent")
        authorised = st.checkbox(
            "I am checking my own email address or have permission to check it.",
            key="pg_authorised_email_lookup_v3",
        )
        breach_consent = st.checkbox(
            "I understand that the full email address will be sent to XposedOrNot for a breach-database lookup.",
            key="pg_breach_consent_v3",
        )

        st.markdown("#### 03 / Optional public exposure self-assessment")
        st.caption("Tick an item only if it is genuinely visible to people who are not authorised to see it. These answers are separate from the email breach lookup.")
        col_1, col_2 = st.columns(2)
        with col_1:
            email_public = st.checkbox("Email address is publicly visible", value=False, key="pg_email_public_v3")
            phone_public = st.checkbox("Phone number is publicly visible", value=False, key="pg_phone_public_v3")
            username_public = st.checkbox("Username is publicly visible", value=False, key="pg_username_public_v3")
            profile_public = st.checkbox("Social profile is public", value=False, key="pg_profile_public_v3")
        with col_2:
            location_public = st.checkbox("Location information is publicly visible", value=False, key="pg_location_public_v3")
            username_reused = st.checkbox("Same username is reused on multiple platforms", value=False, key="pg_username_reused_v3")
            birthdate_public = st.checkbox("Date of birth is publicly visible", value=False, key="pg_birthdate_public_v3")

        submitted = st.form_submit_button("Check email and assess privacy  →", use_container_width=True)

    if submitted:
        clean_email = email.strip().lower()
        clean_username = username.strip()

        if not clean_email:
            st.error("Enter an email address to run the breach lookup.")
        elif clean_email.count("@") != 1 or any(ch.isspace() for ch in clean_email) or "." not in clean_email.split("@", 1)[1]:
            st.error("Enter an email address in a valid format, such as name@example.com.")
        elif not authorised:
            st.error("Please confirm that this is your email address or that you have permission to check it.")
        elif not breach_consent:
            st.error("Please provide consent before sending the email address to the external breach-check provider.")
        else:
            answers = {
                "email_public": email_public,
                "phone_public": phone_public,
                "username_public": username_public,
                "profile_public": profile_public,
                "location_public": location_public,
                "username_reused": username_reused,
                "birthdate_public": birthdate_public,
            }

            with st.spinner("Checking the email against known breach records..."):
                breach_check = check_email_breaches(clean_email)

            result = assess_risk(answers, breach_count=len(breach_check.get("breaches", [])))
            result["breach_check"] = breach_check

            if breach_check.get("status") == "found":
                names = breach_check.get("breaches", [])
                result["findings"].append(
                    "Email matched known breach record(s): " + ", ".join(names)
                )
                result["recommendations"].append(
                    "Change the password on each affected service and anywhere the same password was reused; enable multi-factor authentication."
                )

            masked_id = mask_identifier(clean_email, clean_username)
            scan_id = save_scan(masked_id, result)
            st.session_state["last_result"] = result
            st.session_state["last_scan_id"] = scan_id
            st.session_state["last_identifier"] = masked_id
            st.success("Email lookup completed and the masked assessment summary was saved to your local scan history.")

    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        score = int(result["score"])
        level = result["level"]
        breach_check = result.get("breach_check", {"status": "not_checked", "breaches": []})

        st.markdown("---")
        section_label("EMAIL BREACH LOOKUP RESULT")
        if breach_check.get("status") == "found":
            breach_names = breach_check.get("breaches", [])
            st.error("KNOWN BREACH MATCH FOUND — this email appears in the provider's indexed breach records.")
            st.markdown('<div class="panel-title">Matching breach records</div>', unsafe_allow_html=True)
            for name in breach_names:
                st.markdown(f'<div class="finding">⚠ &nbsp;{name}</div>', unsafe_allow_html=True)
            st.caption("A match means the provider has a record associating this email with the listed breach dataset(s). It does not tell you whether the account is currently accessible or whether a password still works.")
        elif breach_check.get("status") == "not_found":
            st.success("NO MATCHING RECORD FOUND in the XposedOrNot dataset checked.")
            st.caption("This does not prove that the mailbox is fake, unused, or has never been breached. It only means this provider returned no matching record at the time of the check.")
        elif breach_check.get("status") == "rate_limited":
            st.warning("The breach provider rate limit was reached. Please wait before trying again.")
            st.caption(breach_check.get("message", "The provider limited this request."))
        elif breach_check.get("status") == "error":
            st.warning("The external breach lookup could not be completed. Your self-assessment result is shown separately.")
            st.caption(breach_check.get("message", "Please check your internet connection and try again later."))
        else:
            st.info("No external breach lookup result is available for this assessment.")

        st.markdown("---")
        section_label("COMBINED PRIVACY RISK ASSESSMENT")
        result_left, result_right = st.columns([1, 1.3])
        with result_left:
            st.markdown(
                f'<div class="panel" style="min-height:220px;">'
                f'<div class="mini-label">COMBINED PRIVACY RISK SCORE</div>'
                f'<div class="mini-value" style="font-size:46px;">{score}<span style="font-size:17px;color:#8fa7bb;"> / 100</span></div>'
                f'<div style="margin:12px 0;">{risk_pill(level)}</div>'
                f'<div class="panel-copy">Assessment reference: #{st.session_state.get("last_scan_id", "-")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.progress(min(max(score, 0), 100) / 100)
        with result_right:
            st.markdown('<div class="panel-title">What this score means</div>', unsafe_allow_html=True)
            if level == "HIGH":
                st.warning("The combined risk score is high. This may be due to multiple selected exposure indicators, multiple breach matches, or both.")
            elif level == "MEDIUM":
                st.info("The combined risk score is medium. Review the breach matches and selected exposure indicators.")
            else:
                st.success("The current assessment signals are low. This does not prove that the email or accounts are risk-free.")
            m_self, m_breach, m_count = st.columns(3)
        m_self.metric("Self-assessment component", str(result.get("self_assessment_score", 0)) + "/100")
        m_breach.metric("Breach component", str(result.get("breach_score", 0)) + "/100")
        m_count.metric("Matching breach records", len(breach_check.get("breaches", [])))
        st.caption("Prototype scoring rule: one matching breach = 35 points; two or three = 55; four or more = 75. The final score is the higher of the breach component and the checkbox self-assessment component. This is an illustrative project heuristic, not an industry-standard risk score. If the external lookup fails, the breach component is zero and the result is incomplete.")

        findings_col, rec_col = st.columns(2)
        with findings_col:
            st.markdown('<div class="panel-title">Exposure indicators and findings</div>', unsafe_allow_html=True)
            if result["findings"]:
                for finding in result["findings"]:
                    st.markdown(f'<div class="finding">⚠ &nbsp;{finding}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="recommendation">✓ &nbsp;No optional public exposure indicators were selected.</div>', unsafe_allow_html=True)
        with rec_col:
            st.markdown('<div class="panel-title">Recommended actions</div>', unsafe_allow_html=True)
            for recommendation in result["recommendations"]:
                st.markdown(f'<div class="recommendation">↗ &nbsp;{recommendation}</div>', unsafe_allow_html=True)

        st.caption("Data source: XposedOrNot public email breach-check API. Results depend on the provider's indexed records and availability.")


# ------------------------------------------------------------
# SCAN HISTORY PAGE
# ------------------------------------------------------------
elif page == "Scan History":
    page_header(
        "LOCAL RECORDS",
        "Assessment history",
        "Review the most recent privacy assessments saved in your local SQLite database.",
    )

    if scans:
        history_data = []
        for item in scans:
            history_data.append({
                "Scan ID": item.get("id"),
                "Identifier": item.get("identifier"),
                "Score": f'{item.get("risk_score", 0)}/100',
                "Risk level": item.get("risk_level"),
                "Breach status": item.get("breach_status", "not_checked"),
                "Breach count": item.get("breach_count", 0),
                "Date": item.get("created_at"),
            })
        st.dataframe(pd.DataFrame(history_data), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("#### Inspect a saved assessment")
        chosen_id = st.selectbox("Choose scan reference", [item["id"] for item in scans])
        chosen = next(item for item in scans if item["id"] == chosen_id)
        det1, det2, det3 = st.columns(3)
        det1.metric("Risk score", f'{chosen.get("risk_score", 0)}/100')
        det2.metric("Risk level", chosen.get("risk_level", "-"))
        det3.metric("Saved at", str(chosen.get("created_at", "-")))
        bstatus = chosen.get("breach_status", "not_checked")
        bcount = chosen.get("breach_count", 0)
        st.write("**Email breach lookup:**", bstatus.replace("_", " ").upper(), "—", bcount, "matching breach record(s)")
        if bstatus == "found":
            try:
                st.write("**Matched breach names:**", ", ".join(json.loads(chosen.get("breach_names") or "[]")))
            except (TypeError, ValueError):
                pass

        fcol, rcol = st.columns(2)
        with fcol:
            st.markdown('<div class="panel-title">Recorded findings</div>', unsafe_allow_html=True)
            findings = json.loads(chosen.get("findings") or "[]")
            if findings:
                for finding in findings:
                    st.markdown(f'<div class="finding">⚠ &nbsp;{finding}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="panel-copy">No exposure indicators were recorded.</div>', unsafe_allow_html=True)
        with rcol:
            st.markdown('<div class="panel-title">Recorded recommendations</div>', unsafe_allow_html=True)
            recommendations = json.loads(chosen.get("recommendations") or "[]")
            for recommendation in recommendations:
                st.markdown(f'<div class="recommendation">↗ &nbsp;{recommendation}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="panel" style="text-align:center;padding:42px 18px;">'
            '<div style="font-size:32px;">▤</div><div class="panel-title">Your history is empty</div>'
            '<div class="panel-copy">Run a new assessment and your saved records will appear here.</div></div>',
            unsafe_allow_html=True,
        )


# ------------------------------------------------------------
# PROJECT DETAILS PAGE
# ------------------------------------------------------------
elif page == "Project Details":
    page_header(
        "ABOUT THE SYSTEM",
        "Project architecture",
        "A clear view of the current prototype components and their responsibilities.",
    )

    st.markdown(
        '<div class="panel"><div class="pill pill-teal">CURRENT PROTOTYPE</div>'
        '<div class="panel-title" style="margin-top:10px;">Digital Footprint and Privacy Risk Assessment System</div>'
        '<div class="panel-copy">Privacy Guard helps users review public exposure indicators and, with explicit consent, check an email against the XposedOrNot indexed breach dataset. It also provides a separate rule-based self-assessment.</div></div>',
        unsafe_allow_html=True,
    )

    section_label("SYSTEM COMPONENTS")
    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="panel"><div class="pill pill-blue">FRONTEND</div><div class="panel-title" style="margin-top:12px;">Streamlit · app.py</div><div class="panel-copy">Displays navigation, input forms, dashboard charts, results and history.</div></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel"><div class="pill pill-teal">BACKEND</div><div class="panel-title" style="margin-top:12px;">Python · risk_engine.py</div><div class="panel-copy">Calls the breach-check provider, applies self-assessment rules and creates recommendations.</div></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="panel"><div class="pill pill-orange">DATABASE</div><div class="panel-title" style="margin-top:12px;">SQLite · database.py</div><div class="panel-copy">Stores masked identifiers, assessment results, findings and timestamps.</div></div>', unsafe_allow_html=True)

    section_label("RISK CLASSIFICATION")
    risk_a, risk_b, risk_c = st.columns(3)
    with risk_a:
        st.markdown('<div class="panel"><div class="pill pill-teal">0–29</div><div class="panel-title" style="margin-top:12px;">LOW</div><div class="panel-copy">Few selected exposure indicators.</div></div>', unsafe_allow_html=True)
    with risk_b:
        st.markdown('<div class="panel"><div class="pill pill-blue">30–59</div><div class="panel-title" style="margin-top:12px;">MEDIUM</div><div class="panel-copy">Some selected exposure indicators.</div></div>', unsafe_allow_html=True)
    with risk_c:
        st.markdown('<div class="panel"><div class="pill pill-orange">60–100</div><div class="panel-title" style="margin-top:12px;">HIGH</div><div class="panel-copy">Multiple or higher-weight indicators selected.</div></div>', unsafe_allow_html=True)

    st.markdown("#### Current scope and next development steps")
    st.write("**Implemented:** Streamlit interface, rule-based scoring, recommendations, masked scan identifiers and SQLite scan history.")
    st.write("**Implemented:** consent-based email breach lookup through XposedOrNot, rule-based exposure assessment, combined prototype scoring, masked identifiers and local SQLite history.")
    st.write("**Next development:** authentication, additional permitted public sources, evidence confidence, downloadable reports and expanded testing.")
    st.info("The system checks only the provider’s indexed breach records. It does not verify that a mailbox exists, search every breach ever reported, retrieve passwords, crawl private accounts or prove that an account is currently compromised. The risk weights are project heuristics and require validation before real-world use.")


footer()
