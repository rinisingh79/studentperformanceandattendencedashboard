from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from analyze_data import (  # noqa: E402
    compute_department_summary,
    compute_overall_stats,
    compute_subject_summary,
)


def _sample_summary() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002", "STU003", "STU004"],
            "Department": ["CSE", "ECE", "CSE", "ME"],
            "Attendance_Pct": [90.0, 60.0, 70.0, 80.0],
            "Overall_Avg": [85.0, 40.0, 72.0, np.nan],
            "Pass_Fail": ["Pass", "Pass", "Pass", "Not Available"],
            "CS201": [86.0, 42.0, 70.0, np.nan],
            "MA201": [84.0, 38.0, 74.0, np.nan],
        }
    )


def test_compute_overall_stats_metrics():
    stats = compute_overall_stats(_sample_summary())
    assert stats["students"] == 4
    assert stats["mean_marks"] == 65.67
    assert stats["median_marks"] == 72.0
    assert stats["mean_attendance"] == 75.0
    assert stats["pass_rate_pct"] == 75.0
    assert stats["low_attendance_count"] == 2
    assert stats["at_risk_count"] == 1
    assert stats["low_attendance_only_count"] == 1
    assert stats["incomplete_marks_count"] == 1
    assert isinstance(stats["attendance_marks_corr"], float)


def test_compute_overall_stats_empty_dataframe():
    stats = compute_overall_stats(_sample_summary().iloc[0:0])
    assert stats["students"] == 0
    assert stats["mean_marks"] is None
    assert stats["attendance_marks_corr"] is None


def test_compute_department_summary_groups_and_sorts():
    dept = compute_department_summary(_sample_summary())
    assert list(dept["Department"]) == ["CSE", "ECE", "ME"]
    cse = dept.loc[dept["Department"] == "CSE"].iloc[0]
    assert int(cse["Students"]) == 2
    assert float(cse["Mean_Marks"]) == 78.5
    assert float(cse["Mean_Attendance"]) == 80.0


def test_compute_subject_summary_tracks_missing_counts():
    subj = compute_subject_summary(_sample_summary(), ["CS201", "MA201", "MISSING"])
    assert list(subj["Subject_Code"]) == ["CS201", "MA201"]
    cs201 = subj.loc[subj["Subject_Code"] == "CS201"].iloc[0]
    assert float(cs201["Mean"]) == 66.0
    assert float(cs201["Min"]) == 42.0
    assert float(cs201["Max"]) == 86.0
    assert int(cs201["Missing_Count"]) == 1
