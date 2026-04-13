# ⚡ AI Lead Qualifier — Rapid Acceleration Partners

An AI-powered B2B sales tool that qualifies leads instantly using **real-time web search + LLaMA 3.3**. Built with Groq, Tavily, and Streamlit.

> Built as a GTM (Go-To-Market) engineering project to automate B2B lead qualification for AI + automation companies.

---

## 📸 Screenshots

![Dashboard](Dashboard.png)
![Lead Card](Lead%20card.png)
![Outreach Message](Outreach%20message.png)
![Email Generator](Email%20generator.png)


---

## 🎯 What It Does

A salesperson normally spends **2-3 hours** manually researching companies before making calls. This tool does it in **seconds**.

Type a company name → AI searches the web → gives you a full sales intelligence report:

- ✅ **Fit Score** (1-10) — HOT / WARM / WEAK lead classification
- 🌐 **Real Web Search** — uses Tavily to fetch live company data before scoring
- 📋 **Why Good Fit** — specific reasons the company matches your ICP
- ⚠️ **Objection Handling** — potential pushbacks and how to address them
- ✉️ **Full Cold Email** — personalized outreach email generated per lead
- ❓ **Discovery Questions** — smart questions to ask on the first call
- 📊 **Bulk Analysis** — analyze 10+ companies at once via CSV upload
- ⬇️ **Export to CSV** — download all leads for Google Sheets / CRM

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core language |
| Streamlit | Web UI dashboard |
| Groq API | LLM inference (LLaMA 3.3-70b) |
| Tavily API | Real-time web search |
| Pandas | Data handling & CSV export |

---

## 🚀 How to Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/Roopa0812/AI-Sales-Tool.git
cd AI-Sales-Tool
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get free API keys
- **Groq** → https://console.groq.com (free)
- **Tavily** → https://tavily.com (free tier)

### 4. Run the app
```bash
streamlit run app.py
```

### 5. Open in browser
Go to `http://localhost:8501` and paste your API keys in the sidebar!

---

## 💡 Features

### Single Company Mode
Type one company name → instant full report

### Bulk Mode
Paste a list of companies or upload a CSV → analyze all at once → export results

### Email Generator
Click "Generate Full Email" on any lead card → get a personalized cold email ready to send

### Google Sheets Export
Export all analyzed leads as CSV → import directly into Google Sheets for CRM tracking

---

## 📁 Project Structure

```
AI-Sales-Tool/
├── app.py           # Streamlit web UI
├── qualifier.py     # AI backend (Groq + Tavily)
├── requirements.txt # Dependencies
└── README.md        # You are here
```

---

## 🎓 About

Built by **Roopa Sri** — B.Tech Computing & Data Science, Sai University Chennai.

This project was built to understand GTM (Go-To-Market) engineering and demonstrate how AI can automate real sales workflows.

---

## 📬 Contact

- 📧 roopareddy403@gmail.com
- 💼 [LinkedIn](https://linkedin.com/in/roopa-sri)
- 🐙 [GitHub](https://github.com/Roopa0812)
