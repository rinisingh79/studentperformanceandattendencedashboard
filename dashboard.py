"""Interactive Student Performance and Attendance Dashboard."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "cleaned"
st.set_page_config(page_title="Student Performance Dashboard", page_icon="🎓", layout="wide")

st.markdown("""
<style>
    .main {background: #f7f9fc;}
    [data-testid="stMetric"] {background: white; padding: 16px; border-radius: 12px;
        border: 1px solid #e7ebf2;}
    h1 {color: #172554;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    path = DATA / "student_summary.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    return df

df = load_data()
st.title("🎓 Student Performance & Attendance Dashboard")
st.caption("Semester 3 · Synthetic academic dataset · Python, Pandas, Plotly and Streamlit")

if df is None:
    st.warning("Cleaned data not found. Generate and clean the sample dataset first.")
    st.code("python python/generate_raw_data.py\npython python/clean_data.py\nstreamlit run dashboard.py")
    st.stop()

required = {"Student_ID", "Department", "Attendance_Pct", "Overall_Avg", "Pass_Fail"}
missing = required - set(df.columns)
if missing:
    st.error(f"Missing required columns: {', '.join(sorted(missing))}")
    st.stop()

df["Low_Attendance"] = df["Attendance_Pct"] < 75
df["At_Risk"] = df["Low_Attendance"] & (df["Overall_Avg"] < 50)
df["Attendance_Category"] = "Attendance >= 75%"
df.loc[df["Low_Attendance"] & ~df["At_Risk"], "Attendance_Category"] = "Low attendance only"
df.loc[df["At_Risk"], "Attendance_Category"] = "At-risk"

st.sidebar.header("Filters")
departments = sorted(df["Department"].dropna().unique().tolist())
selected_departments = st.sidebar.multiselect("Department", departments, default=departments)
status_options = ["All students", "Below 75%", "75% or above", "At-risk", "Low attendance only"]
status = st.sidebar.selectbox("Attendance status", status_options)
view = df[df["Department"].isin(selected_departments)].copy()
if status == "Below 75%":
    view = view[view["Low_Attendance"]]
elif status == "75% or above":
    view = view[~view["Low_Attendance"]]
elif status == "At-risk":
    view = view[view["At_Risk"]]
elif status == "Low attendance only":
    view = view[view["Low_Attendance"] & ~view["At_Risk"]]

total = len(view)
avg_marks = view["Overall_Avg"].mean()
avg_att = view["Attendance_Pct"].mean()
pass_rate = view["Pass_Fail"].eq("Pass").mean() * 100
low_count = int(view["Low_Attendance"].sum())
risk_count = int(view["At_Risk"].sum())

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Students", f"{total:,}")
k2.metric("Average marks", f"{avg_marks:.2f}" if pd.notna(avg_marks) else "—")
k3.metric("Avg attendance", f"{avg_att:.2f}%" if pd.notna(avg_att) else "—")
k4.metric("Pass rate", f"{pass_rate:.1f}%" if pd.notna(pass_rate) else "—")
k5.metric("Low attendance", low_count)
k6.metric("At-risk", risk_count)

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Average marks by department")
    dept = view.groupby("Department", as_index=False)["Overall_Avg"].mean()
    st.plotly_chart(px.bar(dept, x="Department", y="Overall_Avg",
        color="Department", text_auto=".2f", title="Department comparison"),
        use_container_width=True)
with right:
    st.subheader("Attendance categories")
    cat = view["Attendance_Category"].value_counts().rename_axis("Category").reset_index(name="Students")
    st.plotly_chart(px.bar(cat, x="Category", y="Students", color="Category",
        text_auto=True), use_container_width=True)

st.subheader("Subject performance")
subject_codes = [c for c in ["CS201", "CS203", "MA201", "EC201", "HS201"] if c in view.columns]
if subject_codes:
    subject_means = view[subject_codes].mean().rename_axis("Subject").reset_index(name="Average marks")
    st.plotly_chart(px.bar(subject_means, x="Subject", y="Average marks",
        text_auto=".2f", color="Subject"), use_container_width=True)
else:
    st.info("Subject columns are not available in this summary file.")

left, right = st.columns(2)
with left:
    st.subheader("Attendance vs overall marks")
    st.plotly_chart(px.scatter(view, x="Attendance_Pct", y="Overall_Avg",
        color="Attendance_Category", hover_name="Student_Name",
        hover_data=["Student_ID", "Department"], labels={
            "Attendance_Pct": "Attendance (%)", "Overall_Avg": "Overall average"
        }), use_container_width=True)
with right:
    st.subheader("Pass / fail")
    pf = view["Pass_Fail"].value_counts().rename_axis("Result").reset_index(name="Students")
    st.plotly_chart(px.pie(pf, names="Result", values="Students", hole=.55), use_container_width=True)

st.subheader("Student records")
search = st.text_input("Search by student name or ID")
incomplete_only = st.checkbox("Show incomplete marks only")
table = view.copy()
if search:
    mask = table["Student_ID"].astype(str).str.contains(search, case=False, na=False)
    if "Student_Name" in table:
        mask |= table["Student_Name"].astype(str).str.contains(search, case=False, na=False)
    table = table[mask]
if incomplete_only and subject_codes:
    table = table[table[subject_codes].isna().any(axis=1)]
preferred = [c for c in ["Student_ID", "Student_Name", "Department", "Attendance_Pct",
    "Overall_Avg", "Grade", "Pass_Fail", "Attendance_Category"] + subject_codes if c in table]
st.dataframe(table[preferred], use_container_width=True, hide_index=True)
st.download_button("Download filtered student data", table[preferred].to_csv(index=False),
    file_name="filtered_student_summary.csv", mime="text/csv")
st.caption("Project rule: Pass = overall average ≥ 40; low attendance = < 75%; at-risk = attendance < 75% and average < 50%.")
