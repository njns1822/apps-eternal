# Eternal Onboarding Hub

A Streamlit-based POC app for automating Eternal's pre-boarding and onboarding workflow.

## What It Does

1. **Data Import & Cleaning** — Upload ATS CSV exports, auto-validate candidate data, and assign cohorts (Corporate/On Ground/Customer Delight + location variants)
2. **Communication Dashboard** — View communication timelines per candidate, preview personalized Day 1 emails and WhatsApp messages by cohort
3. **Send / Simulate** — Simulate sending batch communications (emails + WhatsApp) for a target DOJ, with a full send log
4. **Analytics** — Visual dashboard of candidates by DOJ, cohort, business unit, and location

## Quick Start (Mac)

### Prerequisites
- Python 3.9+ (check with `python3 --version`)
- If not installed: `brew install python`

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/njns1822/apps-eternal.git
cd apps-eternal

# 2. (Optional) Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

### Demo Walkthrough

1. Go to **Data Import** → upload the `ATS data download.csv` file from this repo
2. Click **Process & Clean Data** → see validation results and cohort assignments
3. Go to **Communication Dashboard** → filter by DOJ/cohort, select a candidate, preview their personalized email and WhatsApp messages
4. Go to **Send / Simulate** → pick a DOJ and communication type, click Simulate Send
5. Go to **Analytics** → see the overview dashboard

## Cohorts

| # | Cohort | Description |
|---|--------|-------------|
| 1 | Corporate - PS Joiner | Gurugram HQ (Pioneer Square) |
| 2 | On Ground - PS Joiner | On-ground roles at HQ |
| 3 | Corporate - City Office | Other office locations |
| 4 | On Ground - Store/Warehouse | Store or warehouse roles |
| 5 | Corporate - Remote | Remote corporate roles |
| 6 | On Ground - Remote | Remote on-ground roles |
| 7 | Customer Delight - ASF | ASF Insignia, Gurugram |
| 8 | Customer Delight - HYD | Raheja Mindspace, Hyderabad |

## Communication Timeline

| Communication | When | Channel |
|--------------|------|---------|
| Day 1 Email | T-4 (or immediately if offer < T-4) | Email |
| WA Msg 1 - Welcome | T-3 (same day as email) | WhatsApp |
| WA Msg 2 - Reminder | T-1 | WhatsApp |
| WA Msg 3 - Manager Details | DOJ (post-sessions) | WhatsApp |
| WA Msg 4 - Laptop Collection | DOJ+1 (city/remote only) | WhatsApp |
| WA Msg 5 - Incomplete Forms | DOJ+1 (if needed) | WhatsApp |

## Files in this Repo

- `app.py` — Main Streamlit application
- `requirements.txt` — Python dependencies
- `ATS data download.csv` — Sample ATS export data
- `Mastersheet.xlsx` — Reference mastersheet format
- `Actual Workflow assisted by AI.pdf` — Current workflow documentation
- `Whatsapp Comms Templates.pdf` — WhatsApp message templates reference