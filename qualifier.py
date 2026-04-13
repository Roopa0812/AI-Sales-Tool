from groq import Groq
import json
from datetime import datetime
import os
import re
try:
    from tavily import TavilyClient
    TAVILY_AVAILABLE = True
except ImportError:
    TAVILY_AVAILABLE = False

RAP_DESCRIPTION = """
Rapid Acceleration Partners (RAP) sells an AI + automation platform.
It helps companies automate boring, manual business tasks like:
- Processing documents and forms
- Handling claims and approvals
- Generating quotes for customers
- Back-office finance tasks
Best customers: Medium to large companies (200+ employees) that still do a lot of manual data entry.
Industries: Manufacturing, Finance, Hospitality, Real Estate, Shared Services.
"""

# ── Web Search ────────────────────────────────────────────────────────────────

def search_company(company_name: str, tavily_key: str) -> str:
    """Search the web for real info about a company using Tavily."""
    if not TAVILY_AVAILABLE or not tavily_key:
        return ""
    try:
        client = TavilyClient(api_key=tavily_key)
        results = client.search(
            query=f"{company_name} company overview employees industry revenue operations",
            max_results=4,
            search_depth="basic"
        )
        snippets = []
        for r in results.get("results", []):
            if r.get("content"):
                snippets.append(r["content"][:400])
        return "\n\n".join(snippets)
    except Exception:
        return ""


# ── Lead Qualification ────────────────────────────────────────────────────────

def qualify_lead(company_name: str, groq_key: str, tavily_key: str = "") -> dict:
    """Qualify a single lead using real web search + Groq LLaMA."""
    client = Groq(api_key=groq_key)

    # Step 1: Get real web data
    web_context = search_company(company_name, tavily_key)
    web_section = f"""
Here is real, up-to-date information found on the web about this company:
{web_context}

Use this information to make your analysis accurate and specific.
""" if web_context else "No web data available. Use your training knowledge."

    # Step 2: Qualify with LLM
    prompt = f"""
You are a senior sales analyst at a B2B software company.

Here is the product you sell:
{RAP_DESCRIPTION}

{web_section}

Now evaluate "{company_name}" as a potential sales lead.

Reply ONLY as a JSON object in this exact format, no extra text, no markdown:
{{
  "company": "{company_name}",
  "overview": "2 sentence description of the company based on real data",
  "fit_score": 8,
  "industry": "detected industry",
  "company_size": "estimated employee count or range",
  "reasons_good_fit": ["specific reason 1", "specific reason 2", "specific reason 3"],
  "potential_objections": ["objection 1", "objection 2"],
  "recommended_first_message": "A short 2-sentence cold outreach message",
  "follow_up_questions": ["question 1", "question 2"],
  "priority": "This week",
  "web_search_used": true
}}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024
    )

    response_text = response.choices[0].message.content.strip()

    if response_text.startswith("```"):
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])

    result = json.loads(response_text)
    result["analyzed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result["web_search_used"] = bool(web_context)
    return result


# ── Email Generator ───────────────────────────────────────────────────────────

def generate_email(report: dict, groq_key: str, sender_name: str = "Roopa") -> dict:
    """Generate a full personalized cold email based on the lead report."""
    client = Groq(api_key=groq_key)

    prompt = f"""
You are an expert B2B sales copywriter.

Write a personalized cold outreach email for this lead:

Company: {report['company']}
Industry: {report.get('industry', 'Unknown')}
Overview: {report.get('overview', '')}
Why good fit: {', '.join(report.get('reasons_good_fit', []))}
Potential objections: {', '.join(report.get('potential_objections', []))}

Product being sold:
{RAP_DESCRIPTION}

Sender name: {sender_name}

Write a cold email that:
- Has a compelling subject line
- Opens with something specific about their company (not generic)
- Explains the value in 2-3 sentences
- Addresses one potential objection subtly
- Has a clear, low-pressure call to action (a 15-min call)
- Sounds human, not robotic
- Is under 150 words total

Reply ONLY as a JSON object, no extra text, no markdown:
{{
  "subject": "email subject line here",
  "body": "full email body here with line breaks as \\n"
}}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=512
    )

    response_text = response.choices[0].message.content.strip()
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])

    return json.loads(response_text)


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_status(score: int) -> str:
    if score >= 8:
        return "HOT"
    elif score >= 5:
        return "WARM"
    else:
        return "WEAK"


def reports_to_csv(reports: list) -> str:
    """Convert list of reports to CSV string."""
    if not reports:
        return ""

    fields = ["company", "fit_score", "industry", "company_size", "priority",
              "analyzed_at", "overview", "recommended_first_message", "web_search_used"]

    lines = [",".join(fields)]
    for r in reports:
        row = []
        for f in fields:
            val = str(r.get(f, "N/A")).replace(",", ";").replace("\n", " ")
            row.append(val)
        lines.append(",".join(row))

    return "\n".join(lines)


def reports_to_sheets_csv(reports: list) -> str:
    """Export clean CSV ready for Google Sheets import."""
    return reports_to_csv(reports)
