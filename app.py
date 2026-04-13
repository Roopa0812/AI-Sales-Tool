import streamlit as st
import pandas as pd
import json
import io
from qualifier import qualify_lead, get_status, reports_to_csv, generate_email

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Lead Qualifier | RAP",
    page_icon="⚡",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Syne', sans-serif; }
.stApp { background: #0a0a0f; color: #e8e8f0; }

.rap-header { padding: 2rem 0 1rem; border-bottom: 1px solid #1e1e2e; margin-bottom: 2rem; }
.rap-title { font-size: 2.4rem; font-weight: 800; letter-spacing: -1px; color: #ffffff; margin: 0; }
.rap-subtitle { font-family: 'DM Mono', monospace; font-size: 0.8rem; color: #5a5a7a; letter-spacing: 2px; text-transform: uppercase; margin-top: 0.3rem; }

.badge-hot  { background:#ff3b3b22; color:#ff6b6b; border:1px solid #ff3b3b55; }
.badge-warm { background:#ff8c0022; color:#ffaa44; border:1px solid #ff8c0055; }
.badge-weak { background:#3b3b5522; color:#8888aa; border:1px solid #3b3b5555; }
.badge { display:inline-block; padding: 4px 14px; border-radius: 20px; font-family: 'DM Mono', monospace; font-size: 0.75rem; font-weight: 500; letter-spacing: 1px; }

.lead-card { background: #111118; border: 1px solid #1e1e2e; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; }
.score-ring { font-size: 2.8rem; font-weight: 800; color: #ffffff; line-height: 1; }
.score-label { font-family: 'DM Mono', monospace; font-size: 0.65rem; color: #5a5a7a; letter-spacing: 2px; }
.section-label { font-family: 'DM Mono', monospace; font-size: 0.65rem; color: #5a5a7a; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 0.5rem; }
.company-name { font-size: 1.4rem; font-weight: 700; color: #ffffff; margin-bottom: 0.2rem; }
.overview-text { color: #8888aa; font-size: 0.88rem; line-height: 1.6; }
.tag { display: inline-block; background: #1a1a2e; border: 1px solid #2a2a4a; border-radius: 6px; padding: 3px 10px; font-size: 0.78rem; color: #aaaacc; margin: 2px; font-family: 'DM Mono', monospace; }
.reason-item { padding: 8px 12px; background: #0d1a0d; border-left: 3px solid #22c55e; border-radius: 0 6px 6px 0; margin-bottom: 6px; font-size: 0.85rem; color: #aaccaa; }
.objection-item { padding: 8px 12px; background: #1a0d0d; border-left: 3px solid #ef4444; border-radius: 0 6px 6px 0; margin-bottom: 6px; font-size: 0.85rem; color: #ccaaaa; }
.outreach-box { background: #0d0d1f; border: 1px solid #2a2a5a; border-radius: 8px; padding: 1rem 1.2rem; font-size: 0.88rem; color: #aaaadd; line-height: 1.7; font-style: italic; }
.email-box { background: #0d1a0d; border: 1px solid #2a5a2a; border-radius: 8px; padding: 1.2rem; font-size: 0.88rem; color: #aaddaa; line-height: 1.8; white-space: pre-wrap; font-family: 'DM Mono', monospace; }
.subject-box { background: #1a1a0d; border: 1px solid #5a5a2a; border-radius: 8px; padding: 0.8rem 1.2rem; font-size: 0.9rem; color: #ddddaa; font-weight: 600; margin-bottom: 0.5rem; }
.web-badge { display:inline-block; background:#0d1a2e; border:1px solid #2a4a7a; border-radius:20px; padding:3px 10px; font-family:'DM Mono',monospace; font-size:0.7rem; color:#6688cc; margin-left:8px; }
.metric-box { background: #111118; border: 1px solid #1e1e2e; border-radius: 10px; padding: 1rem 1.2rem; text-align: center; }
.metric-num { font-size: 2rem; font-weight: 800; color: #fff; }
.metric-lbl { font-family: 'DM Mono', monospace; font-size: 0.65rem; color: #5a5a7a; letter-spacing: 2px; text-transform: uppercase; }

section[data-testid="stSidebar"] { background: #080810 !important; border-right: 1px solid #1e1e2e; }
.stTextInput > div > div > input, .stTextArea > div > div > textarea { background: #111118 !important; border: 1px solid #2a2a4a !important; color: #e8e8f0 !important; border-radius: 8px !important; font-family: 'DM Mono', monospace !important; }
.stButton > button { background: #ffffff !important; color: #0a0a0f !important; border: none !important; border-radius: 8px !important; font-family: 'Syne', sans-serif !important; font-weight: 700 !important; padding: 0.6rem 2rem !important; }
.stButton > button:hover { background: #ddddff !important; }
hr { border-color: #1e1e2e !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "reports" not in st.session_state:
    st.session_state.reports = []
if "emails" not in st.session_state:
    st.session_state.emails = {}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚡ RAP Lead Qualifier")
    st.markdown("---")

    groq_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
    tavily_key = st.text_input("Tavily API Key", type="password", placeholder="tvly-...")
    sender_name = st.text_input("Your Name (for emails)", placeholder="Roopa")

    if tavily_key:
        st.success("🌐 Web Search ON — real data!")
    else:
        st.warning("⚠ No Tavily key — AI will guess")

    st.markdown("---")
    mode = st.radio("Mode", ["Single Company", "Bulk (List / CSV)"])
    st.markdown("---")

    if st.session_state.reports:
        total = len(st.session_state.reports)
        hot = sum(1 for r in st.session_state.reports if r.get("fit_score", 0) >= 8)
        warm = sum(1 for r in st.session_state.reports if 5 <= r.get("fit_score", 0) < 8)
        st.markdown(f"**Session:** {total} analyzed · 🔴 {hot} hot · 🟡 {warm} warm")

        csv_data = reports_to_csv(st.session_state.reports)
        st.download_button("⬇ Export All as CSV", data=csv_data, file_name="rap_leads.csv", mime="text/csv")

        st.markdown("**📊 Open in Google Sheets:**")
        st.markdown("1. Go to sheets.google.com\n2. File → Import → Upload the CSV\n3. Done!")

        if st.button("Clear All"):
            st.session_state.reports = []
            st.session_state.emails = {}
            st.rerun()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rap-header">
    <p class="rap-subtitle">Rapid Acceleration Partners · GTM Intelligence</p>
    <h1 class="rap-title">AI Lead Qualifier</h1>
</div>
""", unsafe_allow_html=True)

if not groq_key:
    st.info("👈 Enter your Groq API key in the sidebar to get started.")
    st.stop()

# ── Single mode ───────────────────────────────────────────────────────────────
if mode == "Single Company":
    col1, col2 = st.columns([3, 1])
    with col1:
        company_input = st.text_input("Company Name", placeholder="e.g. Marriott International")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_btn = st.button("Analyze →")

    if analyze_btn and company_input:
        with st.spinner(f"{'🌐 Searching web + analyzing' if tavily_key else 'Analyzing'} {company_input}..."):
            try:
                report = qualify_lead(company_input, groq_key, tavily_key)
                st.session_state.reports.insert(0, report)
            except Exception as e:
                st.error(f"Error: {e}")

# ── Bulk mode ─────────────────────────────────────────────────────────────────
else:
    tab1, tab2 = st.tabs(["📋 Paste List", "📁 Upload CSV"])

    with tab1:
        bulk_text = st.text_area("Company names (one per line)",
            placeholder="Marriott International\nTata Consultancy Services\nSiemens AG", height=150)
        if st.button("Analyze All →"):
            companies = [c.strip() for c in bulk_text.split("\n") if c.strip()]
            if companies:
                progress = st.progress(0)
                for i, company in enumerate(companies):
                    with st.spinner(f"Analyzing {company}..."):
                        try:
                            report = qualify_lead(company, groq_key, tavily_key)
                            st.session_state.reports.insert(0, report)
                        except Exception as e:
                            st.error(f"Error for {company}: {e}")
                    progress.progress((i + 1) / len(companies))
                st.success(f"Done! Analyzed {len(companies)} companies.")

    with tab2:
        uploaded = st.file_uploader("Upload CSV with a 'company' column", type=["csv"])
        if uploaded and st.button("Analyze CSV →"):
            df = pd.read_csv(uploaded)
            col = next((c for c in df.columns if "company" in c.lower()), df.columns[0])
            companies = df[col].dropna().tolist()
            progress = st.progress(0)
            for i, company in enumerate(companies):
                with st.spinner(f"Analyzing {company}..."):
                    try:
                        report = qualify_lead(str(company), groq_key, tavily_key)
                        st.session_state.reports.insert(0, report)
                    except Exception as e:
                        st.error(f"Error for {company}: {e}")
                progress.progress((i + 1) / len(companies))
            st.success(f"Done! Analyzed {len(companies)} companies.")

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.reports:
    st.markdown("---")
    st.markdown("### Results")

    reports = st.session_state.reports
    total = len(reports)
    hot = sum(1 for r in reports if r.get("fit_score", 0) >= 8)
    warm = sum(1 for r in reports if 5 <= r.get("fit_score", 0) < 8)
    weak = total - hot - warm
    avg = round(sum(r.get("fit_score", 0) for r in reports) / total, 1) if total else 0

    c1, c2, c3, c4 = st.columns(4)
    for col, num, lbl in [(c1, total, "TOTAL"), (c2, hot, "HOT 🔴"), (c3, warm, "WARM 🟡"), (c4, avg, "AVG SCORE")]:
        with col:
            st.markdown(f'<div class="metric-box"><div class="metric-num">{num}</div><div class="metric-lbl">{lbl}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    for report in reports:
        if "error" in report:
            st.error(f"❌ {report['company']}: {report['error']}")
            continue

        score = report.get("fit_score", 0)
        status = get_status(score)
        badge_class = {"HOT": "badge-hot", "WARM": "badge-warm", "WEAK": "badge-weak"}[status]
        badge_emoji = {"HOT": "🔴 HOT LEAD", "WARM": "🟡 WARM LEAD", "WEAK": "⚫ WEAK FIT"}[status]
        web_badge = '<span class="web-badge">🌐 Web Search Used</span>' if report.get("web_search_used") else ""

        with st.expander(f"{report['company']}  ·  Score {score}/10  ·  {badge_emoji}", expanded=(score >= 8)):
            left, right = st.columns([2, 1])

            with left:
                st.markdown(f"""
                <div class="company-name">{report['company']} {web_badge}</div>
                <span class="badge {badge_class}">{badge_emoji}</span>
                <br><br>
                <div class="section-label">Overview</div>
                <div class="overview-text">{report.get('overview', '')}</div>
                """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown('<div class="section-label">Why Good Fit</div>', unsafe_allow_html=True)
                    for r in report.get("reasons_good_fit", []):
                        st.markdown(f'<div class="reason-item">✓ {r}</div>', unsafe_allow_html=True)
                with col_b:
                    st.markdown('<div class="section-label">Potential Objections</div>', unsafe_allow_html=True)
                    for o in report.get("potential_objections", []):
                        st.markdown(f'<div class="objection-item">⚠ {o}</div>', unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown('<div class="section-label">Suggested Outreach Message</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="outreach-box">"{report.get("recommended_first_message", "")}"</div>', unsafe_allow_html=True)

                if report.get("follow_up_questions"):
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="section-label">Discovery Questions</div>', unsafe_allow_html=True)
                    for q in report["follow_up_questions"]:
                        st.markdown(f"• {q}")

                # ── Email Generator ───────────────────────────────────────────
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown('<div class="section-label">📧 Full Cold Email Generator</div>', unsafe_allow_html=True)

                email_key = report['company']
                if email_key in st.session_state.emails:
                    email = st.session_state.emails[email_key]
                    st.markdown(f'<div class="subject-box">Subject: {email["subject"]}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="email-box">{email["body"]}</div>', unsafe_allow_html=True)
                    st.download_button(
                        "⬇ Download Email",
                        data=f"Subject: {email['subject']}\n\n{email['body']}",
                        file_name=f"email_{report['company'].replace(' ','_')}.txt",
                        mime="text/plain",
                        key=f"email_dl_{email_key}"
                    )
                else:
                    if st.button(f"✉ Generate Full Email for {report['company']}", key=f"gen_email_{email_key}"):
                        with st.spinner("Writing personalized email..."):
                            try:
                                email = generate_email(report, groq_key, sender_name or "Roopa")
                                st.session_state.emails[email_key] = email
                                st.rerun()
                            except Exception as e:
                                st.error(f"Email error: {e}")

            with right:
                st.markdown(f"""
                <div style="text-align:center; padding: 1.5rem; background:#111118; border:1px solid #1e1e2e; border-radius:12px;">
                    <div class="score-label">FIT SCORE</div>
                    <div class="score-ring">{score}<span style="font-size:1rem;color:#5a5a7a">/10</span></div>
                    <br>
                    <div class="section-label">Priority</div>
                    <div style="color:#aaaacc; font-size:0.9rem;">{report.get('priority','—')}</div>
                    <br>
                    <div class="section-label">Industry</div>
                    <div class="tag">{report.get('industry','—')}</div>
                    <br>
                    <div class="section-label">Company Size</div>
                    <div style="color:#aaaacc; font-size:0.85rem;">{report.get('company_size','—')}</div>
                    <br>
                    <div class="section-label">Analyzed</div>
                    <div style="color:#5a5a7a; font-size:0.75rem; font-family:'DM Mono',monospace;">{report.get('analyzed_at','')}</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.download_button(
                    "⬇ Download JSON",
                    data=json.dumps(report, indent=2),
                    file_name=f"report_{report['company'].replace(' ','_')}.json",
                    mime="application/json",
                    key=f"dl_{report['company']}_{report.get('analyzed_at','')}"
                )
