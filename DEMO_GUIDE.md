# Eternal Onboarding Hub — Presenter Demo Guide

## For: Nandini | Demo Date: May 25, 2026

---

## Part 1: Setup Before the Demo

### On Your Mac

```bash
# Open Terminal and run these commands:
git clone https://github.com/njns1822/apps-eternal.git
cd apps-eternal
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

**Tip:** Do a dry run before the demo. Upload the CSV once, click through all tabs, and make sure everything loads smoothly.

### Pre-Demo Checklist
- [ ] App is running in browser
- [ ] `ATS data download.csv` file is saved somewhere easy to find (it's in the repo folder)
- [ ] Browser is in full-screen or maximized
- [ ] Close any tabs with sensitive/unrelated data

---

## Part 2: Data Security Talking Points

This is a common question — here's how to answer confidently:

### "Where does the data go?"

> "The app runs **100% locally on your machine**. No data is uploaded to any cloud server, no external APIs are called, and nothing leaves your laptop. When you close the browser tab, all session data is gone."

### "Is candidate PII protected?"

> "Yes. The data lives only in your browser session while the app is running. There is no database — nothing is written to disk. When the app stops, the data disappears from memory. The CSV file itself stays wherever you saved it on your machine, just like any other file."

### "What about the 'Send' feature — does it actually send emails/WhatsApp?"

> "No. The Send tab is a **simulation only**. It shows what *would* be sent and logs it in a table, but no actual emails or WhatsApp messages go out. In a production version, we would integrate with approved tools like YAMM for email or the WhatsApp Business API, with proper authentication and audit trails."

### "What if we want to go to production?"

> "For production, we would add:
> - **Authentication** — login for HR team members only
> - **Role-based access** — different views for different team roles
> - **Encrypted database** — candidate data stored securely with encryption at rest
> - **Audit logging** — full trail of who sent what, when
> - **SMTP / WhatsApp API integration** — real sending through approved, compliant channels
> - **SOC 2 / GDPR compliance** — data handling aligned with company policies
>
> This POC demonstrates the workflow and logic. The security layer is a standard add-on when we move to production."

### "Can someone else access this?"

> "Only if they are on the same network AND know the exact URL. For the demo, we can use `localhost` which is only accessible from this machine. In production, this would sit behind a VPN or corporate SSO."

### Quick Summary Table (if asked to show on screen)

| Concern | Answer |
|---------|--------|
| Data stored in cloud? | No — runs 100% locally |
| Data written to disk? | No — in-memory session only |
| Emails actually sent? | No — simulation only |
| External APIs called? | No — zero network calls |
| Who can access? | Only the machine running it |

---

## Part 3: Demo Walkthrough Script

**Total demo time: ~8-10 minutes**

---

### Scene 1: The Problem (1 min)

**What to say:**

> "Today, our pre-boarding workflow involves several manual steps:
>
> 1. We download ATS data as a CSV twice a day
> 2. We manually clean it, check emails, assign cohorts in a Google Sheet
> 3. We manually filter by DOJ and draft Day 1 emails using YAMM
> 4. We manually send WhatsApp messages for each cohort with different templates
>
> This takes significant time every day, is error-prone, and doesn't scale. What if we could automate all of this?"

---

### Scene 2: Data Import & Cleaning (2-3 min)

**Click:** Sidebar → "Data Import"

**What to do:**
1. Click "Browse files" and select `ATS data download.csv`
2. Point out: "The raw file has 50+ columns and hundreds of rows"
3. Click **"Process & Clean Data"**

**What to say:**

> "In one click, the system:
> - Filters to only actionable candidates (Offer-Accepted, Offered, Selected)
> - Extracts only the columns we care about
> - **Validates** every record — checks for missing emails, phone numbers, DOJ
> - **Auto-assigns cohorts** based on induction type and office location — Corporate PS, On Ground, City Office, Remote, Customer Delight ASF/HYD
>
> Look at the right panel — you can see the cohort breakdown and any validation issues flagged. No more manual checking."

**Point out:**
- The metrics at the top (Total, Valid, Issues, Unique DOJs)
- The cohort bar chart
- The processed data table at the bottom

---

### Scene 3: Communication Dashboard (2-3 min)

**Click:** Sidebar → "Communication Dashboard"

**What to do:**
1. Show the filters (DOJ, Cohort)
2. Point out the timeline table — each candidate has their exact communication dates calculated
3. Select a **Gurugram HQ candidate** from the dropdown
4. Click through the tabs: Email, WA Msg 1, WA Msg 2, etc.
5. Then switch to a **Remote candidate** — show how the template changes automatically

**What to say:**

> "The system automatically calculates when each communication should go out — T-4 for the Day 1 email, T-3 for the first WhatsApp, T-1 for the reminder.
>
> Watch this — when I select a Gurugram HQ joiner, the email includes Pioneer Square address, Board Room venue, and the full Day 1 schedule. But when I switch to a Remote joiner, the template automatically changes — no office address, just the Zoom link.
>
> Same for WhatsApp — each cohort gets the right reporting location, the right venue, the right details. **Zero manual drafting.**"

**Key moment:** Show the same message type for two different cohorts side-by-side to demonstrate the personalization.

---

### Scene 4: Send / Simulate (1-2 min)

**Click:** Sidebar → "Send / Simulate"

**What to do:**
1. Select "Day 1 Email (T-4)" from the dropdown
2. Pick a DOJ date (use May 25 or May 28 — these have the most candidates)
3. Show the candidate list that appears
4. Click **"Simulate Send"**
5. Watch the progress bar fill up
6. Point out the Send Log table below

**What to say:**

> "In production, this button would actually send the emails via SMTP and WhatsApp messages via the Business API. For this demo, it simulates the send and logs everything.
>
> Notice the log — it records the timestamp, candidate name, channel, communication type, recipient, and cohort. This gives us a **full audit trail** of every communication."

**If asked about YAMM:** "This would replace YAMM entirely. Instead of manually filtering in Google Sheets and using a Chrome extension, the system handles targeting, personalization, and sending in one click."

---

### Scene 5: Analytics (1 min)

**Click:** Sidebar → "Analytics"

**What to say:**

> "Finally, a quick dashboard view — how many candidates by DOJ, by cohort, by business unit, by location. Plus data quality metrics and communication stats. This gives the People Team visibility without digging through spreadsheets."

---

### Scene 6: Wrap-Up & Next Steps (1 min)

**What to say:**

> "To summarize what this POC demonstrates:
>
> | Before | After |
> |--------|-------|
> | Manual CSV download + cleanup twice daily | One-click import with auto-validation |
> | Manual cohort assignment in Google Sheets | Auto-assigned based on role + location |
> | Manual email drafting via YAMM | Auto-personalized templates by cohort |
> | Manual WhatsApp copy-paste per candidate | Batch send with cohort-specific messages |
> | No audit trail | Full send log with timestamps |
>
> **Next steps for production:**
> 1. Connect to ATS API for real-time data pull (no more CSV downloads)
> 2. Integrate SMTP for actual email sending
> 3. Integrate WhatsApp Business API for real messaging
> 4. Add user authentication and role-based access
> 5. Deploy on internal infrastructure with SSO"

---

## Part 4: Handling Common Questions

| Question | Answer |
|----------|--------|
| "Can this connect to our ATS directly?" | "Yes — in production we'd use the ATS API instead of CSV uploads. The processing logic stays the same." |
| "What about candidates who get rescheduled?" | "We can add a status tracking feature — when a DOJ changes, the communication timeline auto-recalculates." |
| "Can we customize the email templates?" | "Absolutely. The templates are configurable. We can add a template editor in a future version so the People Team can update wording without touching code." |
| "How long did this take to build?" | "This POC was built in one session to demonstrate the concept. A production version with full integrations would be a phased rollout." |
| "What about on-ground / store joiners who might not have email?" | "The system supports WhatsApp-first communication. For candidates without email, we can configure WhatsApp as the primary channel." |
| "Can other teams use this?" | "The architecture is flexible. The cohort logic and templates can be adapted for any team's onboarding workflow." |

---

## Part 5: Troubleshooting

| Issue | Fix |
|-------|-----|
| `command not found: python3` | Install Python: `brew install python` |
| `command not found: pip` | Use `pip3` instead of `pip` |
| App won't start | Make sure you're in the `apps-eternal` folder and the venv is activated |
| Browser shows error | Refresh the page (Cmd+R). If persists, stop the app (Ctrl+C in Terminal) and restart with `streamlit run app.py` |
| CSV upload doesn't work | Make sure you're uploading the `ATS data download.csv` file, not the Excel |
| Port 8501 in use | Run `streamlit run app.py --server.port 8502` |