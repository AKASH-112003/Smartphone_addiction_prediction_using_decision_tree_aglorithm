import streamlit as st
import pandas as pd
import joblib as jb
import mysql.connector
from decimal import Decimal
import plotly.graph_objects as go
import plotly.express as px
import urllib.parse
from datetime import datetime

# ---------------------------------------------------------
# 1. Page Configuration & Clean Dark/Light Blue Executive UI
# ---------------------------------------------------------
st.set_page_config(
    page_title="Campus Smartphone Addiction Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
    /* Clean Soft Light Blue Background */
    .stApp {
        background-color: #F4F7FB;
        color: #0F172A;
    }
    /* Crisp Dark Text on All Inputs & Labels */
    label, .stRadio label, .stRadio p, .stSelectbox label, .stNumberInput label,
    .stTextInput label, .stMultiSelect label, [data-testid="stWidgetLabel"] p {
        color: #1E293B !important;
        font-weight: 600 !important;
    }
    /* Professional Tab Styling */
    button[data-baseweb="tab"] p {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 0.96rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #1E3A8A !important;
        font-weight: 700 !important;
    }
    /* Dark Blue Header Banner */
    .hero-box {
        background: linear-gradient(135deg, #0F2952 0%, #1E3A8A 100%);
        color: #FFFFFF;
        padding: 1.4rem 1.8rem;
        border-radius: 10px;
        margin-bottom: 1.2rem;
        box-shadow: 0 3px 10px rgba(15, 41, 82, 0.14);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        color: #FFFFFF;
        letter-spacing: -0.01em;
    }
    .hero-sub {
        font-size: 0.94rem;
        color: #BFDBFE;
        margin-top: 0.25rem;
    }
    /* Subtle Status Banners */
    .banner-addicted {
        background-color: #FEF2F2;
        border: 1px solid #FECACA;
        border-left: 6px solid #DC2626;
        border-radius: 8px;
        padding: 1.1rem 1.35rem;
        margin-bottom: 1rem;
    }
    .banner-safe {
        background-color: #F0FDF4;
        border: 1px solid #BBF7D0;
        border-left: 6px solid #16A34A;
        border-radius: 8px;
        padding: 1.1rem 1.35rem;
        margin-bottom: 1rem;
    }
    .banner-caution {
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 6px solid #D97706;
        border-radius: 8px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }
    /* Light Blue Escalation Box */
    .escalation-box {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 6px solid #1E3A8A;
        border-radius: 8px;
        padding: 1.05rem 1.3rem;
        margin-top: 0.8rem;
        margin-bottom: 1rem;
        color: #0F172A;
    }
    /* Clean Detail Rectangle Cards */
    .detail-card {
        background-color: #FFFFFF;
        border: 1px solid #DBEAFE;
        border-top: 3px solid #1E3A8A;
        border-radius: 8px;
        padding: 0.65rem 0.9rem;
        margin-bottom: 0.6rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .detail-label {
        font-size: 0.75rem;
        font-weight: 700;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .detail-val {
        font-size: 0.98rem;
        font-weight: 600;
        color: #0F172A;
        margin-top: 0.15rem;
    }
    .rec-item {
        background-color: #FFFFFF;
        border: 1px solid #DBEAFE;
        border-left: 4px solid #2563EB;
        border-radius: 6px;
        padding: 0.7rem 1rem;
        margin-bottom: 0.5rem;
        font-size: 0.93rem;
        color: #1E293B;
    }
    .mail-btn {
        display: inline-block;
        background-color: #1E3A8A;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 0.58rem 1.2rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.92rem;
        margin-top: 0.4rem;
    }
    .mail-btn:hover {
        background-color: #0F2952;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DBEAFE;
        border-top: 3px solid #1E3A8A;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetricLabel"] p {
        color: #475569 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #0F2952 !important;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. Hardcoded Configuration
# ---------------------------------------------------------
MODEL_PATH = r"C:\Users\ELCOT\Exercise\Decision_Tree\Smartphone_addiction_model.joblit"
SENDER_EMAIL = "akashss112003@gmail.com"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "######",
    "database": "smartphone_db"
}

MODEL_COLUMNS = [
    'age', 'daily_screen_time_hours', 'social_media_hours', 'gaming_hours',
    'work_study_hours', 'sleep_hours', 'notifications_per_day', 'app_opens_per_day',
    'weekend_screen_time', 'stress_level', 'academic_work_impact',
    'gender_Female', 'gender_Male', 'gender_Other', 'gender_Unknown'
]

STRESS_MAP = {"High": 0, "Low": 1, "Medium": 2}
IMPACT_MAP = {"No": 0, "Yes": 1}

ROLE_CONFIG = {
    "Student": {
        "table": "student_records",
        "pk": "student_id",
        "contact_col": "parent_contact",
        "contact_label": "Parent Contact",
        "default_report_to": "Parents & HOD"
    },
    "Teaching Staff": {
        "table": "teaching_staff_records",
        "pk": "emp_id",
        "contact_col": "contact_number",
        "contact_label": "Staff Contact",
        "default_report_to": "HOD / Principal"
    },
    "Non-Teaching Staff": {
        "table": "non_teaching_staff_records",
        "pk": "emp_id",
        "contact_col": "contact_number",
        "contact_label": "Staff Contact",
        "default_report_to": "Admin Officer / Supervisor"
    }
}

AUTHORITY_EMAILS = {
    "Parents & HOD": "hod.parents@college.edu",
    "HOD": "hod@college.edu",
    "Principal": "principal@college.edu",
    "HOD / Principal": "principal@college.edu",
    "Admin Officer": "admin@college.edu",
    "Security Supervisor": "security@college.edu",
    "Estate Manager": "estate@college.edu",
    "Lab In-Charge / HOD": "labincharge@college.edu",
    "Transport Officer": "transport@college.edu",
    "Maintenance Head": "maintenance@college.edu",
    "Admin Officer / Supervisor": "admin@college.edu"
}

# ---------------------------------------------------------
# 3. Cached Model Loader & MySQL Helpers
# ---------------------------------------------------------
@st.cache_resource
def load_model(path: str):
    return jb.load(path)

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def fetch_member_options_by_category(category: str) -> list[str]:
    """Returns dropdown options formatted as 'Name (ID) | Role' when All, or 'Name (ID)'."""
    conn = None
    cursor = None
    options = []
    roles_to_fetch = list(ROLE_CONFIG.keys()) if category == "All" else [category]
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        for r in roles_to_fetch:
            cfg = ROLE_CONFIG[r]
            cursor.execute(f"SELECT {cfg['pk']}, name FROM {cfg['table']} ORDER BY name ASC")
            for rec_id, name in cursor.fetchall():
                if category == "All":
                    options.append(f"{name} ({rec_id}) | {r}")
                else:
                    options.append(f"{name} ({rec_id})")
        return sorted(options)
    except mysql.connector.Error:
        return []
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def fetch_single_record(role: str, rec_id: str) -> dict | None:
    cfg = ROLE_CONFIG[role]
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {cfg['table']} WHERE {cfg['pk']} = %s", (rec_id,))
        row = cursor.fetchone()
        if not row:
            return None
        col_names = [col[0] for col in cursor.description]
        clean_vals = [float(v) if isinstance(v, Decimal) else v for v in row]
        return dict(zip(col_names, clean_vals))
    except mysql.connector.Error as err:
        st.error(f"Database query error: {err}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def fetch_all_records(role: str) -> pd.DataFrame:
    cfg = ROLE_CONFIG[role]
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {cfg['table']} ORDER BY {cfg['pk']} ASC")
        rows = cursor.fetchall()
        col_names = [col[0] for col in cursor.description]
        clean_rows = [[float(v) if isinstance(v, Decimal) else v for v in r] for r in rows]
        return pd.DataFrame(clean_rows, columns=col_names)
    except mysql.connector.Error as err:
        st.error(f"Failed to load table `{cfg['table']}`: {err}")
        return pd.DataFrame()
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def fetch_combined_all_records() -> pd.DataFrame:
    """Combines all 3 tables into one unified DataFrame with Category & Member_ID."""
    frames = []
    for r, cfg in ROLE_CONFIG.items():
        df_r = fetch_all_records(r)
        if not df_r.empty:
            df_r = df_r.copy()
            df_r.insert(0, "Category", r)
            df_r.insert(1, "Member_ID", df_r[cfg["pk"]])
            df_r["Contact"] = df_r[cfg["contact_col"]]
            frames.append(df_r)
    if not frames:
        return pd.DataFrame()
    common_cols = [
        "Category", "Member_ID", "name", "age", "gender", "daily_screen_time_hours",
        "social_media_hours", "gaming_hours", "work_study_hours", "sleep_hours",
        "notifications_per_day", "app_opens_per_day", "weekend_screen_time",
        "stress_level", "academic_work_impact", "Contact", "report_to", "addicted_label"
    ]
    return pd.concat([f[common_cols] for f in frames], ignore_index=True)

def insert_record(role: str, data: dict) -> tuple[bool, str]:
    cfg = ROLE_CONFIG[role]
    table = cfg["table"]
    pk_col = cfg["pk"]
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        if role == "Student":
            query = f"""
                INSERT INTO {table} (
                    student_id, name, domain, year, age, gender,
                    prev_semester_mark, current_semester_mark, parent_contact, report_to,
                    daily_screen_time_hours, social_media_hours, gaming_hours,
                    work_study_hours, sleep_hours, notifications_per_day,
                    app_opens_per_day, weekend_screen_time, stress_level,
                    academic_work_impact, addicted_label
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            values = (
                data["student_id"], data["name"], data["domain"], int(data["year"]),
                int(data["age"]), data["gender"],
                round(float(data["prev_semester_mark"]), 2),
                round(float(data["current_semester_mark"]), 2),
                data["parent_contact"], data["report_to"],
                round(float(data["daily_screen_time_hours"]), 2),
                round(float(data["social_media_hours"]), 2),
                round(float(data["gaming_hours"]), 2),
                round(float(data["work_study_hours"]), 2),
                round(float(data["sleep_hours"]), 2),
                int(data["notifications_per_day"]), int(data["app_opens_per_day"]),
                round(float(data["weekend_screen_time"]), 2),
                data["stress_level"], data["academic_work_impact"], int(data["addicted_label"])
            )
        elif role == "Teaching Staff":
            query = f"""
                INSERT INTO {table} (
                    emp_id, name, designation, department, experience_years, age, gender,
                    contact_number, report_to, daily_screen_time_hours, social_media_hours,
                    gaming_hours, work_study_hours, sleep_hours, notifications_per_day,
                    app_opens_per_day, weekend_screen_time, stress_level,
                    academic_work_impact, addicted_label
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            values = (
                data["emp_id"], data["name"], data["designation"], data["department"],
                int(data["experience_years"]), int(data["age"]), data["gender"],
                data["contact_number"], data["report_to"],
                round(float(data["daily_screen_time_hours"]), 2),
                round(float(data["social_media_hours"]), 2),
                round(float(data["gaming_hours"]), 2),
                round(float(data["work_study_hours"]), 2),
                round(float(data["sleep_hours"]), 2),
                int(data["notifications_per_day"]), int(data["app_opens_per_day"]),
                round(float(data["weekend_screen_time"]), 2),
                data["stress_level"], data["academic_work_impact"], int(data["addicted_label"])
            )
        else:
            query = f"""
                INSERT INTO {table} (
                    emp_id, name, role, shift, age, gender,
                    contact_number, report_to, daily_screen_time_hours, social_media_hours,
                    gaming_hours, work_study_hours, sleep_hours, notifications_per_day,
                    app_opens_per_day, weekend_screen_time, stress_level,
                    academic_work_impact, addicted_label
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            values = (
                data["emp_id"], data["name"], data["role"], data["shift"],
                int(data["age"]), data["gender"],
                data["contact_number"], data["report_to"],
                round(float(data["daily_screen_time_hours"]), 2),
                round(float(data["social_media_hours"]), 2),
                round(float(data["gaming_hours"]), 2),
                round(float(data["work_study_hours"]), 2),
                round(float(data["sleep_hours"]), 2),
                int(data["notifications_per_day"]), int(data["app_opens_per_day"]),
                round(float(data["weekend_screen_time"]), 2),
                data["stress_level"], data["academic_work_impact"], int(data["addicted_label"])
            )
        cursor.execute(query, values)
        conn.commit()
        return True, f"Record **{data['name']} ({data[pk_col]})** saved successfully to `{table}`."
    except mysql.connector.IntegrityError:
        return False, f"ID **`{data[pk_col]}`** already exists in `{table}`. Please use a unique ID."
    except mysql.connector.Error as err:
        return False, f"MySQL Insert Error: {err}"
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# ---------------------------------------------------------
# 4. ML Preprocessing, Recommendations & Report Builders
# ---------------------------------------------------------
def preprocess_features(record_dict: dict) -> pd.DataFrame:
    df = pd.DataFrame([record_dict])
    for g in ["Female", "Male", "Other", "Unknown"]:
        df[f"gender_{g}"] = (df["gender"] == g).astype(int)
    df["stress_level"] = df["stress_level"].map(STRESS_MAP)
    df["academic_work_impact"] = df["academic_work_impact"].map(IMPACT_MAP)
    return df[MODEL_COLUMNS]

def generate_recommendations(row: dict, prediction: int) -> list[str]:
    tips = []
    if float(row["social_media_hours"]) > 3.0:
        tips.append(f"Social Media Usage ({row['social_media_hours']:.2f} hrs/day): Set a daily app timer of <= 90 minutes and enable grayscale mode during study/work hours.")
    if float(row["gaming_hours"]) > 2.0:
        tips.append(f"Gaming Hours ({row['gaming_hours']:.2f} hrs/day): Restrict gaming to scheduled evening breaks and enable Do Not Disturb on campus.")
    if float(row["sleep_hours"]) < 6.5:
        tips.append(f"Sleep Deficit ({row['sleep_hours']:.2f} hrs/night): Charge the smartphone outside the bedroom 45 minutes before bedtime to restore 7–8 hours of sleep.")
    if int(row["notifications_per_day"]) > 120:
        tips.append(f"Notification Overload ({int(row['notifications_per_day'])}/day): Disable non-essential push notifications and use scheduled summaries.")
    if int(row["app_opens_per_day"]) > 100:
        tips.append(f"Frequent Checking ({int(row['app_opens_per_day'])} opens/day): Batch message checks between classes or work blocks.")
    if float(row["weekend_screen_time"]) > float(row["daily_screen_time_hours"]) + 2.0:
        tips.append(f"Weekend Screen Spike ({row['weekend_screen_time']:.2f} hrs vs {row['daily_screen_time_hours']:.2f} hrs weekday): Plan offline weekend activities like sports or reading.")
    if not tips:
        if prediction == 1:
            tips.append("General Risk Reduction: Schedule a wellness check-in and track weekly screen-time trends via Digital Wellbeing tools.")
        else:
            tips.append("Healthy Habits Maintained: Screen usage is balanced. Continue maintaining digital boundaries before sleep and during duty/study hours.")
    return tips

def build_html_report(role: str, row: dict, prediction: int, probs: list[float], tips: list[str]) -> str:
    cfg = ROLE_CONFIG[role]
    pk_col = cfg["pk"]
    status = "ADDICTED (HIGH RISK)" if prediction == 1 else "NOT ADDICTED (LOW RISK)"
    status_color = "#DC2626" if prediction == 1 else "#16A34A"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M IST")

    rows_html = "".join([
        f"<tr><td style='padding:8px 12px;border:1px solid #CBD5E1;font-weight:bold;background:#EFF6FF;'>{k.replace('_', ' ').title()}</td><td style='padding:8px 12px;border:1px solid #CBD5E1;'>{v}</td></tr>"
        for k, v in row.items() if k not in ["Status", "YearLabel"]
    ])
    tips_html = "".join([f"<li style='margin-bottom:6px;'>{t}</li>" for t in tips])
    report_to = row.get("report_to", cfg["default_report_to"])
    contact_val = row.get(cfg["contact_col"], "N/A")

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Smartphone Addiction Report - {row['name']}</title></head>
<body style="font-family:Arial,sans-serif;background:#F4F7FB;padding:24px;color:#0F172A;">
  <div style="max-width:780px;margin:auto;background:#FFFFFF;border:2px solid #1E3A8A;border-radius:10px;overflow:hidden;">
    <div style="background:#0F2952;color:#FFFFFF;padding:20px 24px;">
      <h2 style="margin:0;">Campus Smartphone Addiction Assessment Report</h2>
      <p style="margin:4px 0 0 0;color:#BFDBFE;">Generated: {now_str} | Category: {role} | Prepared by: {SENDER_EMAIL}</p>
    </div>
    <div style="padding:20px 24px;">
      <div style="padding:14px 18px;border-left:8px solid {status_color};background:#F8FAFC;border-radius:6px;margin-bottom:18px;">
        <h3 style="margin:0;color:{status_color};">{status}</h3>
        <p style="margin:4px 0 0 0;"><strong>{row['name']}</strong> ({row[pk_col]}) &bull; Addicted Risk: <strong>{probs[1]*100:.2f}%</strong> &bull; Safe Confidence: <strong>{probs[0]*100:.2f}%</strong></p>
      </div>
      <h3 style="color:#1E3A8A;border-bottom:2px solid #DBEAFE;padding-bottom:6px;">Complete Member Details</h3>
      <table style="width:100%;border-collapse:collapse;margin-bottom:18px;">{rows_html}</table>
      <h3 style="color:#1E3A8A;border-bottom:2px solid #DBEAFE;padding-bottom:6px;">Escalation &amp; Reporting</h3>
      <p><strong>Report To:</strong> {report_to} &nbsp;|&nbsp; <strong>{cfg['contact_label']}:</strong> {contact_val}</p>
      <h3 style="color:#1E3A8A;border-bottom:2px solid #DBEAFE;padding-bottom:6px;">Actionable Recommendations</h3>
      <ul>{tips_html}</ul>
    </div>
  </div>
</body>
</html>"""

def build_mailto_link(role: str, row: dict, prediction: int, probs: list[float], tips: list[str]) -> str:
    cfg = ROLE_CONFIG[role]
    pk_col = cfg["pk"]
    report_to = row.get("report_to", cfg["default_report_to"])
    to_email = AUTHORITY_EMAILS.get(report_to, "admin@college.edu")
    status = "ADDICTED" if prediction == 1 else "NOT ADDICTED"
    subject = f"[{status}] Smartphone Addiction Report - {row['name']} ({row[pk_col]}) [{role}]"
    body_lines = [
        f"Respected {report_to},", "",
        f"Please find below the Smartphone Addiction Assessment Report for {row['name']} ({row[pk_col]}).",
        f"Category: {role}", f"Prediction Status: {status}",
        f"Addicted Risk Probability: {probs[1]*100:.2f}%",
        f"Daily Screen Time: {row['daily_screen_time_hours']} hrs | Sleep: {row['sleep_hours']} hrs",
        f"Notifications/Day: {int(row['notifications_per_day'])} | App Opens/Day: {int(row['app_opens_per_day'])}",
        f"{cfg['contact_label']}: {row.get(cfg['contact_col'], 'N/A')}", "",
        "Key Recommendations:",
    ] + [f"- {t}" for t in tips] + [
        "", "(Please attach the downloaded HTML report file before sending.)", "",
        f"Sent from: {SENDER_EMAIL}"
    ]
    params = urllib.parse.urlencode({"subject": subject, "body": "\n".join(body_lines)}, quote_via=urllib.parse.quote)
    return f"mailto:{to_email}?{params}"

# ---------------------------------------------------------
# 5. Plotly Charts (Blue Executive Palette)
# ---------------------------------------------------------
def create_gauge_chart(addicted_pct: float):
    color = "#DC2626" if addicted_pct >= 50 else "#16A34A"
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=addicted_pct,
        number={'suffix': "%", 'font': {'size': 32, 'color': color}},
        title={'text': "Addiction Risk Probability", 'font': {'size': 15, 'color': "#0F2952"}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#475569"},
            'bar': {'color': color}, 'bgcolor': "#F4F7FB",
            'steps': [
                {'range': [0, 40], 'color': "#DCFCE7"},
                {'range': [40, 60], 'color': "#FEF3C7"},
                {'range': [60, 100], 'color': "#FEE2E2"},
            ],
            'threshold': {'line': {'color': "#0F2952", 'width': 3}, 'thickness': 0.75, 'value': 50}
        }
    ))
    fig.update_layout(height=265, margin=dict(l=20, r=20, t=48, b=10), paper_bgcolor="#FFFFFF")
    return fig

def create_behavioral_bar_chart(row_dict: dict):
    metrics = {
        "Daily Screen": float(row_dict["daily_screen_time_hours"]),
        "Social Media": float(row_dict["social_media_hours"]),
        "Gaming": float(row_dict["gaming_hours"]),
        "Work / Study": float(row_dict["work_study_hours"]),
        "Sleep": float(row_dict["sleep_hours"]),
        "Weekend Screen": float(row_dict["weekend_screen_time"]),
    }
    chart_df = pd.DataFrame({"Category": list(metrics.keys()), "Hours": list(metrics.values())})
    fig = px.bar(
        chart_df, x="Category", y="Hours", text="Hours", color="Category",
        title="Daily Behavioral Breakdown (Hours)",
        color_discrete_sequence=["#0F2952", "#1E3A8A", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD"]
    )
    fig.update_traces(texttemplate='%{text:.2f}h', textposition='outside')
    fig.update_layout(
        height=265, showlegend=False, margin=dict(l=20, r=20, t=45, b=20),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC", yaxis_title="Hours", xaxis_title=""
    )
    return fig

def create_semester_comparison_chart(prev_mark: float, curr_mark: float):
    comp_df = pd.DataFrame({"Semester": ["Previous Semester", "Current Semester"], "Marks (%)": [prev_mark, curr_mark]})
    curr_color = "#DC2626" if curr_mark < prev_mark else "#16A34A"
    fig = px.bar(
        comp_df, x="Semester", y="Marks (%)", text="Marks (%)", color="Semester",
        title="Semester Academic Performance Comparison",
        color_discrete_map={"Previous Semester": "#1E3A8A", "Current Semester": curr_color}
    )
    fig.update_traces(texttemplate='%{text:.2f}%', textposition='outside')
    fig.update_layout(
        height=255, showlegend=False, yaxis_range=[0, 108],
        margin=dict(l=20, r=20, t=45, b=20), paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC"
    )
    return fig

# ---------------------------------------------------------
# 6. Shared Assessment Report Renderer
# ---------------------------------------------------------
def render_assessment_report(role: str, row: dict, prediction: int, probs: list[float], key_prefix: str = "main"):
    cfg = ROLE_CONFIG[role]
    pk_col = cfg["pk"]
    not_addicted_pct = float(probs[0] * 100)
    addicted_pct = float(probs[1] * 100)
    tips = generate_recommendations(row, prediction)

    if prediction == 1:
        st.markdown(f"""
        <div class="banner-addicted">
            <h3 style="margin:0; color:#991B1B;">⚠️ Prediction: ADDICTED ({addicted_pct:.2f}% Risk)</h3>
            <p style="margin:0.3rem 0 0 0; color:#7F1D1D; font-weight:600;">{row['name']} ({row[pk_col]}) &bull; Category: {role}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="banner-safe">
            <h3 style="margin:0; color:#166534;">✅ Prediction: NOT ADDICTED ({not_addicted_pct:.2f}% Confidence)</h3>
            <p style="margin:0.3rem 0 0 0; color:#14532D; font-weight:600;">{row['name']} ({row[pk_col]}) &bull; Category: {role}</p>
        </div>
        """, unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Addicted Probability", f"{addicted_pct:.2f}%")
    m2.metric("Not Addicted Probability", f"{not_addicted_pct:.2f}%")
    m3.metric("Daily Screen Time", f"{float(row['daily_screen_time_hours']):.2f} hrs")
    m4.metric("Notifications / Day", f"{int(row['notifications_per_day'])}")

    c1, c2 = st.columns([1, 1.35])
    with c1:
        st.plotly_chart(create_gauge_chart(addicted_pct), use_container_width=True, key=f"{key_prefix}_gauge")
    with c2:
        st.plotly_chart(create_behavioral_bar_chart(row), use_container_width=True, key=f"{key_prefix}_bar")

    st.markdown("#### Complete Member Details & Usage Record")
    detail_items = [(k.replace("_", " ").title(), v) for k, v in row.items() if k not in ["Status", "YearLabel"]]
    for i in range(0, len(detail_items), 4):
        cols = st.columns(4)
        for j, (lbl, val) in enumerate(detail_items[i:i + 4]):
            with cols[j]:
                st.markdown(f"""
                <div class="detail-card">
                    <div class="detail-label">{lbl}</div>
                    <div class="detail-val">{val}</div>
                </div>
                """, unsafe_allow_html=True)

    if role == "Student":
        prev_mark = float(row["prev_semester_mark"])
        curr_mark = float(row["current_semester_mark"])
        delta = curr_mark - prev_mark
        st.markdown("#### Academic Impact Comparison")
        a1, a2 = st.columns([1.2, 1])
        with a1:
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("Previous Semester", f"{prev_mark:.2f}%")
            sc2.metric("Current Semester", f"{curr_mark:.2f}%", delta=f"{delta:+.2f}%")
            sc3.metric("Mark Difference", f"{delta:+.2f} pts")
            if prediction == 1 and delta < 0:
                st.markdown(f'<div class="banner-addicted"><strong style="color:#991B1B;">High-Priority Academic Alert:</strong> Addicted and marks dropped by <strong>{abs(delta):.2f} points</strong>. Immediate counseling recommended.</div>', unsafe_allow_html=True)
            elif prediction == 1 and delta >= 0:
                st.markdown(f'<div class="banner-caution"><strong style="color:#92400E;">Caution:</strong> Marks stable/improved (<strong>{delta:+.2f} pts</strong>), but long-term burnout risk remains.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="banner-safe"><strong style="color:#166534;">Positive Reinforcement:</strong> Healthy digital habits maintained (<strong>{delta:+.2f} pts</strong>).</div>', unsafe_allow_html=True)
        with a2:
            st.plotly_chart(create_semester_comparison_chart(prev_mark, curr_mark), use_container_width=True, key=f"{key_prefix}_sem")

    report_to = row.get("report_to", cfg["default_report_to"])
    contact_val = row.get(cfg["contact_col"], "N/A")
    html_report = build_html_report(role, row, prediction, probs, tips)
    mailto_url = build_mailto_link(role, row, prediction, probs, tips)

    st.markdown(f"""
    <div class="escalation-box">
        <div style="font-weight:700; color:#0F2952; font-size:1.02rem; margin-bottom:0.25rem;">
            📋 Official Reporting &amp; Escalation Authority ({role})
        </div>
        <div style="font-size:0.94rem; margin-bottom:0.45rem;">
            <strong>Report To:</strong> {report_to} &nbsp;|&nbsp;
            <strong>{cfg['contact_label']}:</strong> {contact_val} &nbsp;|&nbsp;
            <strong>From:</strong> {SENDER_EMAIL}
        </div>
        <a href="{mailto_url}" class="mail-btn">✉️ Report to {report_to} (Open Email)</a>
    </div>
    """, unsafe_allow_html=True)

    st.download_button(
        label="📄 Download Professional Assessment Report (HTML)",
        data=html_report.encode("utf-8"),
        file_name=f"Report_{row[pk_col]}_{row['name'].replace(' ', '_')}.html",
        mime="text/html",
        key=f"{key_prefix}_dl_report"
    )

    st.markdown("#### Personalized Addiction-Reduction Recommendations")
    for tip in tips:
        st.markdown(f'<div class="rec-item">{tip}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# 7. Load Model, Header & Independent Navigation Tabs
# ---------------------------------------------------------
try:
    model = load_model(MODEL_PATH)
except Exception as e:
    model = None
    st.error(f"Could not load Decision Tree model from `{MODEL_PATH}`: {e}")

st.markdown("""
<div class="hero-box">
    <div class="hero-title">🎓 Campus Smartphone Addiction Management</div>
    <div class="hero-sub">Executive Risk Assessment, Academic Impact Monitoring &amp; Automated MySQL Records</div>
</div>
""", unsafe_allow_html=True)

tab_lookup, tab_new, tab_analytics = st.tabs([
    "🔍 Lookup & Risk Assessment",
    "➕ New Member Predictor (Auto-Save)",
    "📊 Management Analytics & Records"
])

# ---------------------------------------------------------
# TAB 1: Lookup & Risk Assessment (Own Category Selector)
# ---------------------------------------------------------
with tab_lookup:
    lookup_category = st.selectbox(
        "Category",
        options=["All", "Student", "Teaching Staff", "Non-Teaching Staff"],
        index=0,
        key="lookup_cat_select"
    )

    options = fetch_member_options_by_category(lookup_category)
    col_sel, col_btn = st.columns([4, 1])
    with col_sel:
        selected_label = st.selectbox(
            "Search Member by Name or ID",
            options=options,
            index=None,
            placeholder=f"Start typing a name or ID ({lookup_category})...",
            help=f"{len(options)} records available."
        )
    with col_btn:
        st.write("")
        st.write("")
        run_lookup = st.button("Assess Risk", type="primary", use_container_width=True)

    if run_lookup:
        if not model:
            st.error("Model is not loaded. Check the model path.")
        elif not selected_label:
            st.warning("Please select a member from the dropdown.")
        else:
            if lookup_category == "All":
                name_id_part, resolved_role = selected_label.split(" | ")
                selected_id = name_id_part.split("(")[-1].rstrip(")")
            else:
                resolved_role = lookup_category
                selected_id = selected_label.split("(")[-1].rstrip(")")

            record = fetch_single_record(resolved_role, selected_id)
            if record:
                X_in = preprocess_features(record)
                pred = int(model.predict(X_in)[0])
                probs = model.predict_proba(X_in)[0]
                render_assessment_report(resolved_role, record, pred, probs, key_prefix=f"lookup_{selected_id}")
            else:
                st.error(f"Record `{selected_id}` not found.")

# ---------------------------------------------------------
# TAB 2: New Member Predictor (Own Category Selector)
# ---------------------------------------------------------
with tab_new:
    new_category = st.selectbox(
        "Select Category to Add",
        options=["All", "Student", "Teaching Staff", "Non-Teaching Staff"],
        index=1,
        key="new_cat_select"
    )

    if new_category == "All":
        st.info("Please select a specific category (**Student**, **Teaching Staff**, or **Non-Teaching Staff**) to enter a new record and auto-save to MySQL.")
    else:
        cfg_new = ROLE_CONFIG[new_category]
        st.caption(f"All numeric fields support direct typing and +/- buttons. Predictions auto-save to `{cfg_new['table']}`.")

        with st.form(f"new_{cfg_new['table']}_form"):
            st.markdown(f"**1. {new_category} Details**")
            if new_category == "Student":
                p1, p2, p3, p4 = st.columns(4)
                with p1:
                    rec_id = st.text_input("Student ID *", placeholder="e.g., STU1026").strip().upper()
                with p2:
                    name = st.text_input("Full Name *", placeholder="e.g., Akash S").strip()
                with p3:
                    domain = st.selectbox("Domain", ["AI & ML", "Data Science", "Cybersecurity", "Robotics", "Data Analytics", "Computer Science", "Other"])
                with p4:
                    year = st.number_input("Academic Year", min_value=1, max_value=4, value=1, step=1)
                p5, p6, p7, p8 = st.columns(4)
                with p5:
                    prev_mark = st.number_input("Previous Semester Mark (%)", min_value=0.0, max_value=100.0, value=78.0, step=0.5)
                with p6:
                    curr_mark = st.number_input("Current Semester Mark (%)", min_value=0.0, max_value=100.0, value=75.0, step=0.5)
                with p7:
                    contact_val = st.text_input("Parent Contact Number *", placeholder="e.g., 9840012345").strip()
                with p8:
                    report_to = st.text_input("Report To", value="Parents & HOD").strip()

            elif new_category == "Teaching Staff":
                p1, p2, p3, p4 = st.columns(4)
                with p1:
                    rec_id = st.text_input("Employee ID *", placeholder="e.g., TCH126").strip().upper()
                with p2:
                    name = st.text_input("Full Name *", placeholder="e.g., Dr. Kavitha Nair").strip()
                with p3:
                    designation = st.selectbox("Designation", ["Professor", "Associate Prof", "Assistant Prof", "Lecturer", "HOD"])
                with p4:
                    department = st.selectbox("Department", ["AI & ML", "Data Science", "Cybersecurity", "Robotics", "Data Analytics", "Computer Science"])
                p5, p6, p7 = st.columns(3)
                with p5:
                    exp_years = st.number_input("Experience (Years)", min_value=0, max_value=50, value=5, step=1)
                with p6:
                    contact_val = st.text_input("Contact Number *", placeholder="e.g., 9443012345").strip()
                with p7:
                    report_to = st.selectbox("Report To", ["HOD", "Principal", "HOD / Principal"])

            else:
                p1, p2, p3, p4 = st.columns(4)
                with p1:
                    rec_id = st.text_input("Employee ID *", placeholder="e.g., NTC126").strip().upper()
                with p2:
                    name = st.text_input("Full Name *", placeholder="e.g., Kumaravel S").strip()
                with p3:
                    staff_role = st.selectbox("Role", ["Watchman", "Cleaner", "Lab Assistant", "Driver", "Office Clerk", "Gardener", "Electrician", "Plumber", "Other"])
                with p4:
                    shift = st.selectbox("Shift", ["Morning", "Day", "Afternoon", "Night"])
                p5, p6 = st.columns(2)
                with p5:
                    contact_val = st.text_input("Contact Number *", placeholder="e.g., 9789012345").strip()
                with p6:
                    report_to = st.selectbox("Report To", ["Admin Officer", "Security Supervisor", "Estate Manager", "Lab In-Charge / HOD", "Transport Officer", "Maintenance Head"])

            st.markdown("**2. Smartphone Usage Metrics (+/- or Direct Entry)**")
            u1, u2, u3 = st.columns(3)
            with u1:
                age = st.number_input("Age", min_value=16, max_value=75, value=22 if new_category == "Student" else 35, step=1)
                daily_screen = st.number_input("Daily Screen Time (hrs)", min_value=0.0, max_value=24.0, value=7.0, step=0.1)
                social_media = st.number_input("Social Media (hrs)", min_value=0.0, max_value=24.0, value=2.5, step=0.1)
                gaming = st.number_input("Gaming (hrs)", min_value=0.0, max_value=24.0, value=1.0, step=0.1)
            with u2:
                work_study = st.number_input("Work / Study (hrs)", min_value=0.0, max_value=24.0, value=3.0, step=0.1)
                sleep = st.number_input("Sleep (hrs)", min_value=0.0, max_value=24.0, value=7.0, step=0.1)
                weekend_screen = st.number_input("Weekend Screen Time (hrs)", min_value=0.0, max_value=24.0, value=8.5, step=0.1)
                notifications = st.number_input("Notifications per Day", min_value=0, max_value=2000, value=110, step=1)
            with u3:
                app_opens = st.number_input("App Opens per Day", min_value=0, max_value=1000, value=65, step=1)
                gender = st.selectbox("Gender", ["Male", "Female", "Other", "Unknown"])
                stress = st.selectbox("Stress Level", ["Low", "Medium", "High"])
                impact = st.selectbox("Academic / Work Impact", ["No", "Yes"])

            submitted = st.form_submit_button(f"Predict & Save {new_category} to MySQL", type="primary", use_container_width=True)

        if submitted:
            if not model:
                st.error("Model is not loaded.")
            elif not rec_id or not name or not contact_val:
                st.warning("Please fill in all required fields marked with `*`.")
            else:
                new_record = {
                    "name": name, "age": age, "gender": gender, "report_to": report_to,
                    "daily_screen_time_hours": daily_screen, "social_media_hours": social_media,
                    "gaming_hours": gaming, "work_study_hours": work_study, "sleep_hours": sleep,
                    "notifications_per_day": notifications, "app_opens_per_day": app_opens,
                    "weekend_screen_time": weekend_screen, "stress_level": stress,
                    "academic_work_impact": impact,
                }
                if new_category == "Student":
                    new_record.update({
                        "student_id": rec_id, "domain": domain, "year": year,
                        "prev_semester_mark": prev_mark, "current_semester_mark": curr_mark,
                        "parent_contact": contact_val
                    })
                elif new_category == "Teaching Staff":
                    new_record.update({
                        "emp_id": rec_id, "designation": designation, "department": department,
                        "experience_years": exp_years, "contact_number": contact_val
                    })
                else:
                    new_record.update({
                        "emp_id": rec_id, "role": staff_role, "shift": shift,
                        "contact_number": contact_val
                    })

                X_new = preprocess_features(new_record)
                pred = int(model.predict(X_new)[0])
                probs = model.predict_proba(X_new)[0]
                new_record["addicted_label"] = pred

                saved, msg = insert_record(new_category, new_record)
                if saved:
                    st.success(f"💾 {msg}")
                else:
                    st.warning(f"⚠️ Prediction generated, but database insert failed: {msg}")

                render_assessment_report(new_category, new_record, pred, probs, key_prefix=f"new_{rec_id}")

# ---------------------------------------------------------
# TAB 3: Management Analytics & Records (Own Category Selector)
# ---------------------------------------------------------
with tab_analytics:
    analytics_category = st.selectbox(
        "Category",
        options=["All", "Student", "Teaching Staff", "Non-Teaching Staff"],
        index=0,
        key="analytics_cat_select"
    )

    color_map = {"Not Addicted": "#1E3A8A", "Addicted": "#DC2626"}

    if analytics_category == "All":
        df_all = fetch_combined_all_records()
        if df_all.empty:
            st.info("No records found across the database.")
        else:
            df_all["Status"] = df_all["addicted_label"].map({0: "Not Addicted", 1: "Addicted"})
            total_n = len(df_all)
            add_n = int((df_all["addicted_label"] == 1).sum())
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total Campus Members", total_n)
            k2.metric("Addicted Count (%)", f"{add_n} ({(add_n/total_n)*100:.1f}%)")
            k3.metric("Avg Daily Screen Time", f"{df_all['daily_screen_time_hours'].mean():.2f} hrs")
            k4.metric("Avg Sleep Hours", f"{df_all['sleep_hours'].mean():.2f} hrs")

            ch1, ch2 = st.columns(2)
            with ch1:
                g1 = df_all.groupby(["Category", "Status"]).size().reset_index(name="Count")
                fig1 = px.bar(g1, x="Category", y="Count", color="Status", barmode="group",
                              title="Addiction Status Across All Categories", color_discrete_map=color_map)
                fig1.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                st.plotly_chart(fig1, use_container_width=True)
            with ch2:
                g2 = df_all.groupby("Category")["daily_screen_time_hours"].mean().reset_index()
                fig2 = px.bar(g2, x="Category", y="daily_screen_time_hours", text="daily_screen_time_hours",
                              title="Average Daily Screen Time by Category", color_discrete_sequence=["#2563EB"])
                fig2.update_traces(texttemplate='%{text:.2f}h', textposition='outside')
                fig2.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC", yaxis_title="Avg Hours")
                st.plotly_chart(fig2, use_container_width=True)

            st.info("💡 **Click any row** in the table below to view full details, risk prediction, report download, and email escalation.")
            display_cols = [c for c in df_all.columns if c != "Status"]
            event = st.dataframe(df_all[display_cols], use_container_width=True, hide_index=True, on_select="rerun", selection_mode="single-row")

            st.download_button(
                label="📥 Download All Campus Records (CSV)",
                data=df_all[display_cols].to_csv(index=False).encode("utf-8"),
                file_name="campus_all_records.csv",
                mime="text/csv"
            )

            if event and event.selection and event.selection.rows:
                idx = event.selection.rows[0]
                sel_cat = df_all.iloc[idx]["Category"]
                sel_id = df_all.iloc[idx]["Member_ID"]
                full_rec = fetch_single_record(sel_cat, sel_id)
                if full_rec and model:
                    st.divider()
                    st.markdown(f"### Detailed Report: **{full_rec['name']} ({sel_id}) — {sel_cat}**")
                    X_click = preprocess_features(full_rec)
                    c_pred = int(model.predict(X_click)[0])
                    c_probs = model.predict_proba(X_click)[0]
                    render_assessment_report(sel_cat, full_rec, c_pred, c_probs, key_prefix=f"all_click_{sel_id}")

    else:
        cfg_a = ROLE_CONFIG[analytics_category]
        df_all = fetch_all_records(analytics_category)
        if df_all.empty:
            st.info(f"No records available in `{cfg_a['table']}`.")
        else:
            df_all["Status"] = df_all["addicted_label"].map({0: "Not Addicted", 1: "Addicted"})
            total_n = len(df_all)
            add_n = int((df_all["addicted_label"] == 1).sum())
            k1, k2, k3, k4 = st.columns(4)
            k1.metric(f"Total {analytics_category}s", total_n)
            k2.metric("Addicted Count (%)", f"{add_n} ({(add_n/total_n)*100:.1f}%)")
            k3.metric("Avg Daily Screen Time", f"{df_all['daily_screen_time_hours'].mean():.2f} hrs")
            k4.metric("Avg Sleep Hours", f"{df_all['sleep_hours'].mean():.2f} hrs")

            ch1, ch2 = st.columns(2)
            if analytics_category == "Student":
                with ch1:
                    g1 = df_all.groupby(["domain", "Status"]).size().reset_index(name="Count")
                    fig1 = px.bar(g1, x="domain", y="Count", color="Status", barmode="group", title="Addiction Status by Domain", color_discrete_map=color_map)
                    fig1.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig1, use_container_width=True)
                with ch2:
                    df_all["YearLabel"] = "Year " + df_all["year"].astype(int).astype(str)
                    g2 = df_all.groupby(["YearLabel", "Status"]).size().reset_index(name="Count")
                    fig2 = px.bar(g2, x="YearLabel", y="Count", color="Status", barmode="group", title="Addiction Status by Year", color_discrete_map=color_map)
                    fig2.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig2, use_container_width=True)
            elif analytics_category == "Teaching Staff":
                with ch1:
                    g1 = df_all.groupby(["department", "Status"]).size().reset_index(name="Count")
                    fig1 = px.bar(g1, x="department", y="Count", color="Status", barmode="group", title="Addiction Status by Department", color_discrete_map=color_map)
                    fig1.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig1, use_container_width=True)
                with ch2:
                    g2 = df_all.groupby(["designation", "Status"]).size().reset_index(name="Count")
                    fig2 = px.bar(g2, x="designation", y="Count", color="Status", barmode="group", title="Addiction Status by Designation", color_discrete_map=color_map)
                    fig2.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig2, use_container_width=True)
            else:
                with ch1:
                    g1 = df_all.groupby(["role", "Status"]).size().reset_index(name="Count")
                    fig1 = px.bar(g1, x="role", y="Count", color="Status", barmode="group", title="Addiction Status by Role", color_discrete_map=color_map)
                    fig1.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig1, use_container_width=True)
                with ch2:
                    g2 = df_all.groupby(["shift", "Status"]).size().reset_index(name="Count")
                    fig2 = px.bar(g2, x="shift", y="Count", color="Status", barmode="group", title="Addiction Status by Shift", color_discrete_map=color_map)
                    fig2.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
                    st.plotly_chart(fig2, use_container_width=True)

            st.info("💡 **Click any row** in the table below to view full details, risk prediction, report download, and email escalation.")
            display_cols = [c for c in df_all.columns if c not in ["Status", "YearLabel"]]
            event = st.dataframe(df_all[display_cols].reset_index(drop=True), use_container_width=True, hide_index=True, on_select="rerun", selection_mode="single-row")

            st.download_button(
                label=f"📥 Download {analytics_category} Records (CSV)",
                data=df_all[display_cols].to_csv(index=False).encode("utf-8"),
                file_name=f"{cfg_a['table']}_export.csv",
                mime="text/csv"
            )

            if event and event.selection and event.selection.rows:
                idx = event.selection.rows[0]
                clicked_row = df_all[display_cols].reset_index(drop=True).iloc[idx].to_dict()
                if model:
                    st.divider()
                    st.markdown(f"### Detailed Report: **{clicked_row['name']} ({clicked_row[cfg_a['pk']]})**")
                    X_click = preprocess_features(clicked_row)
                    c_pred = int(model.predict(X_click)[0])
                    c_probs = model.predict_proba(X_click)[0]
                    render_assessment_report(analytics_category, clicked_row, c_pred, c_probs, key_prefix=f"cat_click_{clicked_row[cfg_a['pk']]}")