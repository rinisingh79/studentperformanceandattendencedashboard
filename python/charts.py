"""Reusable KPI calculations and Plotly chart builders for the dashboard."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level dashboard KPIs for the filtered student view."""
    if df.empty:
        return {
            "total": 0,
            "avg_marks": float("nan"),
            "avg_attendance": float("nan"),
            "pass_rate": float("nan"),
            "low_attendance": 0,
            "at_risk": 0,
        }

    return {
        "total": len(df),
        "avg_marks": float(df["Overall_Avg"].mean()),
        "avg_attendance": float(df["Attendance_Pct"].mean()),
        "pass_rate": float(df["Pass_Fail"].eq("Pass").mean() * 100),
        "low_attendance": int(df["Low_Attendance"].sum()),
        "at_risk": int(df["At_Risk"].sum()),
    }


def department_marks_chart(df: pd.DataFrame) -> go.Figure:
    """Build bar chart of average overall marks by department."""
    dept = df.groupby("Department", as_index=False)["Overall_Avg"].mean()
    return px.bar(
        dept,
        x="Department",
        y="Overall_Avg",
        color="Department",
        text_auto=".2f",
        title="Department comparison",
    )


def attendance_category_chart(df: pd.DataFrame) -> go.Figure:
    """Build bar chart showing student counts per attendance category."""
    cat = (
        df["Attendance_Category"]
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Students")
    )
    return px.bar(cat, x="Category", y="Students", color="Category", text_auto=True)


def subject_performance_chart(df: pd.DataFrame, subject_codes: list[str]) -> go.Figure:
    """Build bar chart of mean marks across available subjects."""
    subject_means = (
        df[subject_codes]
        .mean()
        .rename_axis("Subject")
        .reset_index(name="Average marks")
    )
    return px.bar(
        subject_means,
        x="Subject",
        y="Average marks",
        text_auto=".2f",
        color="Subject",
    )


def attendance_vs_marks_scatter(df: pd.DataFrame) -> go.Figure:
    """Build scatter plot comparing attendance percentage and overall marks."""
    hover_name = "Student_Name" if "Student_Name" in df.columns else "Student_ID"
    hover_data = [c for c in ["Student_ID", "Department"] if c in df.columns]
    return px.scatter(
        df,
        x="Attendance_Pct",
        y="Overall_Avg",
        color="Attendance_Category",
        hover_name=hover_name,
        hover_data=hover_data,
        labels={
            "Attendance_Pct": "Attendance (%)",
            "Overall_Avg": "Overall average",
        },
    )


def pass_fail_chart(df: pd.DataFrame) -> go.Figure:
    """Build donut chart of pass, fail, and unavailable results."""
    pf = (
        df["Pass_Fail"]
        .value_counts()
        .rename_axis("Result")
        .reset_index(name="Students")
    )
    return px.pie(pf, names="Result", values="Students", hole=0.55)
