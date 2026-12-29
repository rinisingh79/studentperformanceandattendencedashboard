from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from charts import (  # noqa: E402
    attendance_category_chart,
    attendance_vs_marks_scatter,
    compute_kpis,
    department_marks_chart,
    pass_fail_chart,
    subject_performance_chart,
)


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002", "STU003"],
            "Student_Name": ["Asha", "Rohan", "Meera"],
            "Department": ["CSE", "ECE", "CSE"],
            "Attendance_Pct": [85.0, 60.0, 70.0],
            "Overall_Avg": [80.0, 40.0, np.nan],
            "Pass_Fail": ["Pass", "Pass", "Not Available"],
            "Low_Attendance": [False, True, True],
            "At_Risk": [False, True, False],
            "Attendance_Category": [
                "Attendance >= 75%",
                "At-risk",
                "Low attendance only",
            ],
            "CS201": [82.0, 42.0, np.nan],
            "MA201": [78.0, 38.0, np.nan],
        }
    )


def test_compute_kpis_calculates_expected_metrics():
    kpis = compute_kpis(_sample_df())
    assert kpis["total"] == 3
    assert kpis["avg_marks"] == 60.0
    assert round(kpis["avg_attendance"], 2) == 71.67
    assert round(kpis["pass_rate"], 2) == 66.67
    assert kpis["low_attendance"] == 2
    assert kpis["at_risk"] == 1


def test_compute_kpis_handles_empty_dataframe():
    kpis = compute_kpis(_sample_df().iloc[0:0])
    assert kpis["total"] == 0
    assert np.isnan(kpis["avg_marks"])
    assert np.isnan(kpis["avg_attendance"])
    assert np.isnan(kpis["pass_rate"])
    assert kpis["low_attendance"] == 0
    assert kpis["at_risk"] == 0


def test_chart_builders_return_plotly_figures():
    df = _sample_df()
    assert isinstance(department_marks_chart(df), go.Figure)
    assert isinstance(attendance_category_chart(df), go.Figure)
    assert isinstance(subject_performance_chart(df, ["CS201", "MA201"]), go.Figure)
    assert isinstance(attendance_vs_marks_scatter(df), go.Figure)
    assert isinstance(pass_fail_chart(df), go.Figure)


def test_attendance_vs_marks_scatter_without_student_name_column():
    df = _sample_df().drop(columns=["Student_Name"])
    fig = attendance_vs_marks_scatter(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 3
