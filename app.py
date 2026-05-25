import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
import os

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Eternal - Onboarding Hub",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "mastersheet" not in st.session_state:
    st.session_state.mastersheet = None
if "imported_data" not in st.session_state:
    st.session_state.imported_data = None
if "send_log" not in st.session_state:
    st.session_state.send_log = []

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PIONEER_SQUARE = "Pioneer Square Sector 62 Golf Course Extension Road Gurugram Haryana 122098"
ASF_ADDRESS = "ASF Insignia SEZ 5th Floor, B&C Tower Faridabad - Gurugram Rd, Gwal Pahari, Gurugram, 122003"
HYD_ADDRESS = "Raheja Mindspace (Building no. 3A, 3rd Floor), Hitech City, Hyderabad"
ZOOM_LINK = "https://zomato.zoom.us/j/7800375247"

# Relevant columns to extract from ATS CSV
ATS_RELEVANT_COLS = [
    "Status", "full_name", "date_of_joining", "designation", "sub_function",
    "func", "business", "reporting_manager", "job_type", "entity",
    "working_office_address", "location", "reporting_office_address",
    "candidate_phone", "candidate_email", "hrbp_email", "induction_type",
    "assets_required",
]

# Cohort definitions
COHORT_MAP = {
    1: "Corporate - PS Joiner",
    2: "On Ground - PS Joiner",
    3: "Corporate - City Office Joiner",
    4: "On Ground - Store/Warehouse Joiner",
    5: "Corporate - Remote Joiner",
    6: "On Ground - Remote Joiner",
    7: "Customer Delight - ASF",
    8: "Customer Delight - HYD",
}

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def clean_induction_type(val: str) -> str:
    """Normalize the induction_type field from ATS."""
    if pd.isna(val):
        return ""
    return str(val).strip().strip('"').strip("'").lower()


def assign_cohort(row: pd.Series) -> int:
    """Assign a cohort number (1-8) based on induction_type and location."""
    ind = clean_induction_type(row.get("induction_type", ""))
    location = str(row.get("location", "")).strip().lower()
    office = str(row.get("working_office_address", "")).strip().lower()

    is_corporate = "corporate" in ind
    is_on_ground = "on_ground" in ind or "on ground" in ind
    is_customer_delight = "customer_support" in ind or "customer_delight" in ind or "customer delight" in ind

    # Customer Delight cohorts
    if is_customer_delight:
        if "asf" in office or "insignia" in office or "gwal pahari" in office:
            return 7  # Customer Delight - ASF
        if "hyderabad" in location or "hyd" in location or "mindspace" in office:
            return 8  # Customer Delight - HYD
        return 7  # Default CD to ASF

    is_ps = "pioneer square" in office
    is_remote = not office or office == "nan" or office == ""
    is_gurugram_hq = location == "gurugram" and is_ps

    # Corporate cohorts
    if is_corporate:
        if is_gurugram_hq:
            return 1  # Corporate - PS
        if is_remote:
            return 5  # Corporate - Remote
        return 3  # Corporate - City Office

    # On Ground cohorts
    if is_on_ground:
        if is_gurugram_hq:
            return 2  # On Ground - PS
        if is_remote:
            return 6  # On Ground - Remote
        return 4  # On Ground - Store/Warehouse

    # Fallback: guess from induction_type
    if is_remote:
        return 5
    return 3


def validate_row(row: pd.Series) -> list[str]:
    """Return a list of validation issues for a candidate row."""
    issues = []
    if pd.isna(row.get("candidate_email")) or "@" not in str(row.get("candidate_email", "")):
        issues.append("Missing or invalid email")
    if pd.isna(row.get("candidate_phone")) or str(row.get("candidate_phone", "")).strip() in ("", "nan"):
        issues.append("Missing phone number")
    if pd.isna(row.get("date_of_joining")):
        issues.append("Missing DOJ")
    if pd.isna(row.get("full_name")) or str(row.get("full_name", "")).strip() == "":
        issues.append("Missing name")
    if pd.isna(row.get("location")) or str(row.get("location", "")).strip() in ("", "nan"):
        issues.append("Missing work location")
    return issues


def compute_comms_timeline(doj: datetime) -> dict:
    """Compute communication dates relative to DOJ."""
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    t4 = doj - timedelta(days=4)
    t3 = doj - timedelta(days=3)
    t1 = doj - timedelta(days=1)

    # If offer is released within T-2, send Day 1 email immediately
    email_date = max(t4, today)
    wa_msg1_date = max(t3, today)  # Same day as email ideally
    wa_msg2_date = max(t1, today)

    return {
        "Day 1 Email": email_date.strftime("%Y-%m-%d"),
        "WA Msg 1 (Welcome)": wa_msg1_date.strftime("%Y-%m-%d"),
        "WA Msg 2 (Reminder)": wa_msg2_date.strftime("%Y-%m-%d"),
        "WA Msg 3 (Post-DOJ)": doj.strftime("%Y-%m-%d"),
        "WA Msg 4 (Laptop)": (doj + timedelta(days=1)).strftime("%Y-%m-%d"),
    }


def get_email_template(cohort: int, name: str, doj: datetime, office_address: str) -> str:
    """Generate the Day 1 email for a given cohort."""
    day_name = doj.strftime("%A")
    date_str = doj.strftime("%d %B %Y")

    if cohort in (1, 2):
        # PS Joiner (Gurugram HQ)
        venue = "Board Room (Room 1), 2nd Floor, Tower 1" if cohort == 1 else "Room 8, Floor 6, Tower 1"
        return f"""Welcome to Eternal!

We're excited to have you join us and can't wait to kick off this new chapter together.

As you prepare to start your journey with us on {day_name}, {date_str}; here's everything you need to know for Day 1.

When & Where to Arrive
Time: 9:30 AM
Location: Delhi/NCR (Gurugram) Office
Venue: {venue}
Office Address: Pioneer Square, Sector 62, Golf Course Extension Road, Gurugram, Haryana - 122098

Day 1 Schedule
- 9:30 - 10:00 AM  | Break The Ice
- 10:00 - 10:30 AM | Culture Code
- 10:30 - 11:00 AM | Our Journey
- Coffee Break
- 11:30 - 12:30 PM | Onboarding
- 12:30 - 1:00 PM  | How Are You Feeling?
- 1:00 - 1:30 PM   | Fit Check
- Lunch
- 2:45 - 4:00 PM   | Asset Setup
- 4:30 PM onwards  | Business Introduction

If you have any questions, feel free to reach out to welcome@eternal.com.

People Team"""

    if cohort in (3, 4):
        # City Office / Store-Warehouse Joiner
        return f"""Welcome to Eternal!

We're excited to have you join us and can't wait to kick off this new chapter together.

As you prepare to start your journey with us on {day_name}, {date_str}, here's everything you need to know for Day 1.

When & Where to Arrive
Time: 9:30 AM
Location: {office_address}

Induction Details
At 10 AM, please connect with the Central Onboarding Team over Zoom - {ZOOM_LINK}

Day 1 Schedule
- 10:00 - 10:30 AM | Culture Code
- 10:30 - 11:00 AM | Our Journey
- Coffee Break
- 11:30 - 12:30 PM | Onboarding
- 12:30 - 1:00 PM  | How Are You Feeling?
- 1:00 - 1:30 PM   | Fit Check
- Lunch
- 2:45 - 4:00 PM   | Asset Setup
- 4:30 PM onwards  | Business Introduction

If you have any questions, feel free to reach out to welcome@eternal.com.

People Team"""

    if cohort in (5, 6):
        # Remote Joiner
        return f"""Welcome to Eternal!

We're excited to have you join us and can't wait to kick off this new chapter together.

As you prepare to start your journey with us on {day_name}, {date_str}, here's everything you need to know for Day 1.

Induction Details
At 10 AM, please connect with the Central Onboarding Team over Zoom - {ZOOM_LINK}

Day 1 Schedule
- 10:00 - 10:30 AM | Culture Code
- 10:30 - 11:00 AM | Our Journey
- Coffee Break
- 11:30 - 12:30 PM | Onboarding
- 12:30 - 1:00 PM  | How Are You Feeling?
- 1:00 - 1:30 PM   | Fit Check
- Lunch
- 2:45 - 4:00 PM   | Asset Setup
- 4:30 PM onwards  | Business Introduction

If you have any questions, feel free to reach out to welcome@eternal.com.

People Team"""

    if cohort == 7:
        # Customer Delight - ASF
        return f"""Welcome to Eternal!

We're excited to have you join us and can't wait to kick off this new chapter together.

As you prepare to start your journey with us on {day_name}, {date_str}; here's everything you need to know for Day 1.

When & Where to Arrive
Time: 9:30 AM
Location: {ASF_ADDRESS}

Day 1 Schedule
- 9:30 - 10:00 AM  | Break The Ice
- 10:00 - 10:30 AM | Culture Code
- 10:30 - 11:00 AM | Our Journey
- Coffee Break
- 11:30 - 12:30 PM | Onboarding
- 12:30 - 1:00 PM  | How Are You Feeling?
- 1:00 - 1:30 PM   | Fit Check
- Lunch
- 2:45 - 4:00 PM   | Asset Setup
- 4:30 PM onwards  | Business Introduction

If you have any questions, feel free to reach out to welcome@eternal.com.

People Team"""

    if cohort == 8:
        # Customer Delight - HYD
        return f"""Welcome to Eternal!

We're excited to have you join us and can't wait to kick off this new chapter together.

As you prepare to start your journey with us on {day_name}, {date_str}; here's everything you need to know for Day 1.

When & Where to Arrive
Time: 9:30 AM
Location: {HYD_ADDRESS}

Day 1 Schedule
- 9:30 - 10:00 AM  | Break The Ice
- 10:00 - 10:30 AM | Culture Code
- 10:30 - 11:00 AM | Our Journey
- Coffee Break
- 11:30 - 12:30 PM | Onboarding
- 12:30 - 1:00 PM  | How Are You Feeling?
- 1:00 - 1:30 PM   | Fit Check
- Lunch
- 2:45 - 4:00 PM   | Asset Setup
- 4:30 PM onwards  | Business Introduction

If you have any questions, feel free to reach out to welcome@eternal.com.

People Team"""

    return "Template not found for this cohort."


def get_wa_message(msg_num: int, cohort: int, name: str, doj: datetime, office_address: str, manager_name: str = "[Manager Name]", manager_phone: str = "[Manager Phone]") -> str:
    """Generate WhatsApp messages."""
    if msg_num == 1:
        # Same for all cohorts
        return """Hi!

Welcome to Eternal! We're excited to have you join us.

Your Day 1 induction details have been shared on your registered email ID. Please make sure you go through the email carefully, as it contains important information about your joining process.

If you're unable to locate it, kindly check your Spam folder as well.

See you soon! ✨"""

    if msg_num == 2:
        # T-1 reminder - varies by cohort
        if cohort in (1, 2):
            venue = "Board Room, 2nd Floor, Tower 1" if cohort == 1 else "Room 8 - Floor 6 - Tower 1"
            return f"""Hi!

This is a reminder that your Day 1 at Eternal is tomorrow.

Please find your reporting details below:

📍 Reporting Location: Pioneer Square, Sector 62, Golf Course Extension Road, Gurugram, Haryana - 122098
⏰ Reporting Time: 9:30 AM
🏢 Venue: {venue}

Looking forward to welcoming you tomorrow!"""

        if cohort in (3, 4):
            return f"""Hi!

This is a reminder that your Day 1 at Eternal is tomorrow.

Please find your reporting details below:

📍 Reporting Location: {office_address}
⏰ Reporting Time: 9:30 AM

Please use the link below to join the session with the onboarding team at 10:00 AM
🔗 Zoom Link: {ZOOM_LINK}

Looking forward to welcoming you tomorrow!"""

        if cohort in (5, 6):
            return f"""Hi!

This is a reminder that your Day 1 at Eternal is tomorrow.

Please use the link below to join the session with the onboarding team at 10:00 AM
🔗 Zoom Link: {ZOOM_LINK}

Looking forward to welcoming you tomorrow!"""

        if cohort == 7:
            return f"""Hi!

This is a reminder that your Day 1 at Eternal is tomorrow.

Please find your reporting details below:

📍 Reporting Location: {ASF_ADDRESS}
⏰ Reporting Time: 9:30 AM

Looking forward to welcoming you tomorrow!"""

        if cohort == 8:
            return f"""Hi!

This is a reminder that your Day 1 at Eternal is tomorrow.

Please find your reporting details below:

📍 Reporting Location: {HYD_ADDRESS}
⏰ Reporting Time: 9:30 AM

Looking forward to welcoming you tomorrow!"""

    if msg_num == 3:
        # Post-DOJ manager details
        if cohort in (1, 3, 5):  # Corporate
            return f"""Hello,

We hope the sessions today helped you get a good understanding of our culture, ways of working, and what lies ahead.

Sharing details for your Reporting Manager who will guide you on the next steps:

👤 Manager: {manager_name}
📞 Contact: {manager_phone}

Once again, welcome to Eternal! We are excited to have you on this journey with us. Wishing you a great start! 🚀"""
        else:  # On Ground / CD
            return f"""Hello,

Hope you had a good Day 1 induction session today!

Sharing details of your Reporting Manager, who will guide you on your work going forward:

👤 Manager: {manager_name}
📞 Contact: {manager_phone}

Welcome to Eternal and wishing you a great start ahead! 🚀"""

    if msg_num == 4:
        # Laptop collection (City + Remote)
        return f"""Hi,

Your work laptop is ready for collection from your preferred work location. Please collect it at your earliest convenience.

Office Address: {office_address}

If you need any assistance, feel free to contact the People Team."""

    if msg_num == 5:
        # Incomplete joining formalities
        if cohort in (1, 3, 5, 7, 8):  # Corporate + CD
            return """Hi,

It looks like your Joining Formalities Form is still pending from Day 1.

We request you to please complete the form at the earliest, as these details are required for setting up your employee records and payroll.

Thank you!"""
        else:  # On Ground
            return """Hi,

Our records show that your Joining Form was not completed on Day 1.

Please make sure you fill the form today, as it is important for your employee records and salary processing.

Thank you!"""

    return ""


def process_ats_csv(df: pd.DataFrame) -> pd.DataFrame:
    """Process ATS CSV: filter columns, validate, assign cohorts."""
    # Keep only relevant columns that exist
    available = [c for c in ATS_RELEVANT_COLS if c in df.columns]
    processed = df[available].copy()

    # Filter to actionable statuses
    if "Status" in processed.columns:
        valid_statuses = ["Offer-Accepted", "Offered", "Selected"]
        processed = processed[processed["Status"].isin(valid_statuses)].copy()

    # Parse DOJ
    if "date_of_joining" in processed.columns:
        processed["date_of_joining"] = pd.to_datetime(processed["date_of_joining"], errors="coerce")

    # Assign cohort
    processed["Cohort_ID"] = processed.apply(assign_cohort, axis=1)
    processed["Cohort"] = processed["Cohort_ID"].map(COHORT_MAP)

    # Validate
    processed["Validation_Issues"] = processed.apply(lambda r: "; ".join(validate_row(r)) if validate_row(r) else "OK", axis=1)

    # Clean phone numbers
    if "candidate_phone" in processed.columns:
        processed["candidate_phone"] = processed["candidate_phone"].astype(str).str.strip().str.rstrip(".0")

    return processed.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Zomato_logo.png/220px-Zomato_logo.png", width=60)
    st.title("Eternal Onboarding Hub")
    st.caption("Pre-boarding & Onboarding Automation POC")
    st.divider()
    tab_selection = st.radio(
        "Navigate",
        ["📥 Data Import", "📋 Communication Dashboard", "📤 Send / Simulate", "📊 Analytics"],
        label_visibility="collapsed",
    )

# ---------------------------------------------------------------------------
# TAB 1: Data Import
# ---------------------------------------------------------------------------
if tab_selection == "📥 Data Import":
    st.header("📥 Data Import & Cleaning")
    st.markdown("Upload the ATS CSV export to automatically clean, validate, and assign cohorts.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Step 1: Upload ATS CSV")
        uploaded_csv = st.file_uploader("Upload ATS data download CSV", type=["csv"], key="ats_csv")

        if uploaded_csv:
            raw_df = pd.read_csv(uploaded_csv)
            st.success(f"Loaded {len(raw_df)} rows, {len(raw_df.columns)} columns")

            with st.expander("Preview raw data"):
                st.dataframe(raw_df.head(10), use_container_width=True)

            if st.button("Process & Clean Data", type="primary"):
                processed = process_ats_csv(raw_df)
                st.session_state.imported_data = processed
                st.rerun()

    with col2:
        st.subheader("Step 2: Review & Validate")
        if st.session_state.imported_data is not None:
            df = st.session_state.imported_data

            # Summary metrics
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Candidates", len(df))
            m2.metric("Valid", len(df[df["Validation_Issues"] == "OK"]))
            m3.metric("Issues Found", len(df[df["Validation_Issues"] != "OK"]))
            m4.metric("Unique DOJs", df["date_of_joining"].dt.date.nunique())

            # Cohort breakdown
            st.markdown("**Cohort Assignment**")
            cohort_counts = df["Cohort"].value_counts()
            st.bar_chart(cohort_counts)

            # Show issues
            issues_df = df[df["Validation_Issues"] != "OK"]
            if len(issues_df) > 0:
                st.warning(f"{len(issues_df)} candidates have validation issues:")
                st.dataframe(
                    issues_df[["full_name", "candidate_email", "candidate_phone", "date_of_joining", "Validation_Issues"]],
                    use_container_width=True,
                )
            else:
                st.success("All candidates passed validation!")
        else:
            st.info("Upload and process a CSV to see results here.")

    # Show full processed data
    if st.session_state.imported_data is not None:
        st.divider()
        st.subheader("Processed Data")
        display_cols = ["full_name", "date_of_joining", "designation", "location", "candidate_email",
                        "candidate_phone", "Cohort", "Validation_Issues"]
        available_display = [c for c in display_cols if c in st.session_state.imported_data.columns]
        st.dataframe(st.session_state.imported_data[available_display], use_container_width=True, height=400)

# ---------------------------------------------------------------------------
# TAB 2: Communication Dashboard
# ---------------------------------------------------------------------------
elif tab_selection == "📋 Communication Dashboard":
    st.header("📋 Communication Dashboard")

    if st.session_state.imported_data is None:
        st.warning("Please import and process ATS data first (go to Data Import tab).")
    else:
        df = st.session_state.imported_data.copy()

        # Filters
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            doj_dates = sorted(df["date_of_joining"].dropna().dt.date.unique())
            selected_doj = st.multiselect("Filter by DOJ", doj_dates, default=doj_dates)
        with col_f2:
            cohorts = sorted(df["Cohort"].dropna().unique())
            selected_cohorts = st.multiselect("Filter by Cohort", cohorts, default=cohorts)
        with col_f3:
            show_only_valid = st.checkbox("Show only valid candidates", value=True)

        # Apply filters
        mask = (
            df["date_of_joining"].dt.date.isin(selected_doj) &
            df["Cohort"].isin(selected_cohorts)
        )
        if show_only_valid:
            mask = mask & (df["Validation_Issues"] == "OK")
        filtered = df[mask].copy()

        st.markdown(f"**Showing {len(filtered)} candidates**")

        # Communication timeline for each candidate
        if len(filtered) > 0:
            timeline_rows = []
            for _, row in filtered.iterrows():
                doj = row["date_of_joining"]
                if pd.isna(doj):
                    continue
                timeline = compute_comms_timeline(doj.to_pydatetime())
                timeline_rows.append({
                    "Name": row["full_name"],
                    "DOJ": doj.strftime("%Y-%m-%d"),
                    "Cohort": row["Cohort"],
                    "Email": row.get("candidate_email", ""),
                    "Phone": row.get("candidate_phone", ""),
                    **timeline,
                })

            timeline_df = pd.DataFrame(timeline_rows)
            st.dataframe(timeline_df, use_container_width=True, height=400)

            # Preview a specific candidate's communications
            st.divider()
            st.subheader("Preview Communications")

            candidate_names = filtered["full_name"].tolist()
            selected_candidate = st.selectbox("Select candidate to preview", candidate_names)

            if selected_candidate:
                cand = filtered[filtered["full_name"] == selected_candidate].iloc[0]
                doj = cand["date_of_joining"].to_pydatetime()
                cohort_id = cand["Cohort_ID"]
                office_addr = str(cand.get("working_office_address", "")) if not pd.isna(cand.get("working_office_address")) else ""

                preview_tabs = st.tabs(["📧 Day 1 Email", "💬 WA Msg 1", "💬 WA Msg 2", "💬 WA Msg 3", "💬 WA Msg 4", "💬 WA Msg 5"])

                with preview_tabs[0]:
                    st.markdown(f"**To:** {cand.get('candidate_email', 'N/A')}")
                    st.markdown(f"**Subject:** Looking forward to your first day at Eternal!")
                    st.text_area("Email Body", get_email_template(cohort_id, cand["full_name"], doj, office_addr), height=400, key="email_preview")

                for i, tab in enumerate(preview_tabs[1:], start=1):
                    with tab:
                        st.markdown(f"**To:** {cand.get('candidate_phone', 'N/A')} (WhatsApp)")
                        msg = get_wa_message(i, cohort_id, cand["full_name"], doj, office_addr)
                        st.text_area(f"Message {i}", msg, height=300, key=f"wa_preview_{i}")

# ---------------------------------------------------------------------------
# TAB 3: Send / Simulate
# ---------------------------------------------------------------------------
elif tab_selection == "📤 Send / Simulate":
    st.header("📤 Send / Simulate Communications")

    if st.session_state.imported_data is None:
        st.warning("Please import and process ATS data first.")
    else:
        df = st.session_state.imported_data.copy()
        valid_df = df[df["Validation_Issues"] == "OK"].copy()

        st.markdown(f"**{len(valid_df)} candidates ready for communication**")

        col_s1, col_s2 = st.columns(2)

        with col_s1:
            comm_type = st.selectbox("Communication Type", [
                "Day 1 Email (T-4)",
                "WA Msg 1 - Welcome (T-3)",
                "WA Msg 2 - Reminder (T-1)",
                "WA Msg 3 - Post-DOJ Manager Details",
                "WA Msg 4 - Laptop Collection",
                "WA Msg 5 - Incomplete Formalities",
            ])

        with col_s2:
            target_doj = st.date_input("Target DOJ")

        # Filter candidates for the target DOJ
        doj_candidates = valid_df[valid_df["date_of_joining"].dt.date == target_doj]
        st.markdown(f"**{len(doj_candidates)} candidates with DOJ = {target_doj}**")

        if len(doj_candidates) > 0:
            st.dataframe(
                doj_candidates[["full_name", "Cohort", "candidate_email", "candidate_phone"]],
                use_container_width=True,
            )

            if st.button("🚀 Simulate Send", type="primary"):
                msg_num_map = {
                    "Day 1 Email (T-4)": 0,
                    "WA Msg 1 - Welcome (T-3)": 1,
                    "WA Msg 2 - Reminder (T-1)": 2,
                    "WA Msg 3 - Post-DOJ Manager Details": 3,
                    "WA Msg 4 - Laptop Collection": 4,
                    "WA Msg 5 - Incomplete Formalities": 5,
                }
                msg_num = msg_num_map[comm_type]

                progress = st.progress(0)
                for idx, (_, row) in enumerate(doj_candidates.iterrows()):
                    doj = row["date_of_joining"].to_pydatetime()
                    cohort_id = row["Cohort_ID"]
                    office_addr = str(row.get("working_office_address", "")) if not pd.isna(row.get("working_office_address")) else ""

                    if msg_num == 0:
                        channel = "Email"
                        content = get_email_template(cohort_id, row["full_name"], doj, office_addr)
                        recipient = row.get("candidate_email", "N/A")
                    else:
                        channel = "WhatsApp"
                        content = get_wa_message(msg_num, cohort_id, row["full_name"], doj, office_addr)
                        recipient = row.get("candidate_phone", "N/A")

                    log_entry = {
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Candidate": row["full_name"],
                        "Channel": channel,
                        "Type": comm_type,
                        "Recipient": recipient,
                        "Cohort": row["Cohort"],
                        "Status": "✅ Sent (Simulated)",
                    }
                    st.session_state.send_log.append(log_entry)
                    progress.progress((idx + 1) / len(doj_candidates))

                st.success(f"Simulated sending {comm_type} to {len(doj_candidates)} candidates!")
                st.balloons()

        # Show send log
        if st.session_state.send_log:
            st.divider()
            st.subheader("Send Log")
            log_df = pd.DataFrame(st.session_state.send_log)
            st.dataframe(log_df, use_container_width=True, height=300)

            if st.button("Clear Log"):
                st.session_state.send_log = []
                st.rerun()

# ---------------------------------------------------------------------------
# TAB 4: Analytics
# ---------------------------------------------------------------------------
elif tab_selection == "📊 Analytics":
    st.header("📊 Onboarding Analytics")

    if st.session_state.imported_data is None:
        st.warning("Please import and process ATS data first.")
    else:
        df = st.session_state.imported_data.copy()

        # Key metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Candidates", len(df))
        m2.metric("Offer-Accepted", len(df[df["Status"] == "Offer-Accepted"]) if "Status" in df.columns else "N/A")
        m3.metric("Unique Locations", df["location"].nunique() if "location" in df.columns else "N/A")
        m4.metric("Data Quality", f"{len(df[df['Validation_Issues'] == 'OK']) / len(df) * 100:.0f}%")

        col_a1, col_a2 = st.columns(2)

        with col_a1:
            st.subheader("Candidates by DOJ")
            if "date_of_joining" in df.columns:
                doj_counts = df.groupby(df["date_of_joining"].dt.date).size()
                st.bar_chart(doj_counts)

        with col_a2:
            st.subheader("Candidates by Cohort")
            cohort_counts = df["Cohort"].value_counts()
            st.bar_chart(cohort_counts)

        col_a3, col_a4 = st.columns(2)

        with col_a3:
            st.subheader("By Business Unit")
            if "business" in df.columns:
                biz_counts = df["business"].value_counts()
                st.bar_chart(biz_counts)

        with col_a4:
            st.subheader("By Location")
            if "location" in df.columns:
                loc_counts = df["location"].value_counts().head(15)
                st.bar_chart(loc_counts)

        # Communication log stats
        if st.session_state.send_log:
            st.divider()
            st.subheader("Communication Stats")
            log_df = pd.DataFrame(st.session_state.send_log)
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Sent", len(log_df))
            c2.metric("Emails", len(log_df[log_df["Channel"] == "Email"]))
            c3.metric("WhatsApp", len(log_df[log_df["Channel"] == "WhatsApp"]))