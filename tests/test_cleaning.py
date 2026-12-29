from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from clean_data import (  # noqa: E402
    build_student_summary,
    clean_attendance,
    clean_marks,
    clean_students,
)


def test_clean_students_normalizes_aliases_and_deduplicates():
    raw = pd.DataFrame(
        {
            "Student_ID": [" stu001 ", "STU001", "stu002", "stu003", "stu004", "stu005"],
            "Department": [
                "computer science",
                "ECE",
                " Mechanical ",
                "electronics",
                "cse",
                "Civil",
            ],
            "Semester": [3, 3, 3, 3, 3, 3],
        }
    )
    raw_copy = raw.copy(deep=True)

    cleaned = clean_students(raw)

    assert len(cleaned) == 5
    assert list(cleaned["Student_ID"]) == ["STU001", "STU002", "STU003", "STU004", "STU005"]
    assert list(cleaned["Department"]) == ["CSE", "ME", "ECE", "CSE", "CIVIL"]
    # Input DataFrame must not be mutated
    pd.testing.assert_frame_equal(raw, raw_copy)


def test_clean_attendance_recomputes_pct_and_handles_invalid_rows():
    raw = pd.DataFrame(
        {
            "Student_ID": [" stu001 ", "STU001", "stu002", "stu003", "stu004", "stu005"],
            "Semester": [3, 3, 3, 3, 3, 3],
            "Classes_Held": [80, 90, 0, 50, 60, "invalid"],
            "Classes_Attended": [60, 45, 0, 55, -2, 30],
            "Attendance_Pct": [101.0, 50.0, 99.0, 110.0, 10.0, 50.0],
        }
    )
    raw_copy = raw.copy(deep=True)

    cleaned = clean_attendance(raw)

    assert len(cleaned) == 5
    assert cleaned.loc[cleaned["Student_ID"] == "STU001", "Attendance_Pct"].iloc[0] == 75.0
    for invalid_id in ["STU002", "STU003", "STU004", "STU005"]:
        assert pd.isna(
            cleaned.loc[cleaned["Student_ID"] == invalid_id, "Attendance_Pct"].iloc[0]
        )
    pd.testing.assert_frame_equal(raw, raw_copy)


def test_clean_attendance_rounds_to_two_decimals_and_allows_boundaries():
    raw = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002", "STU003"],
            "Semester": [3, 3, 3],
            "Classes_Held": [3, 40, 40],
            "Classes_Attended": [2, 0, 40],
            "Attendance_Pct": [0.0, 0.0, 0.0],
        }
    )

    cleaned = clean_attendance(raw)

    assert list(cleaned["Attendance_Pct"]) == [66.67, 0.0, 100.0]


def test_clean_marks_nullifies_out_of_range_and_deduplicates():
    raw = pd.DataFrame(
        {
            "Student_ID": [" stu001 ", "STU001", "stu002", "stu003", "stu004", "stu005"],
            "Subject_Code": [" cs201 ", "CS201", "ma201", "ec201", "hs201", "cs203"],
            "Marks": [75, 20, -1, 105, "bad", 0],
            "Max_Marks": [100, 100, 100, 100, 100, 100],
        }
    )
    raw_copy = raw.copy(deep=True)

    cleaned = clean_marks(raw)

    assert len(cleaned) == 5
    by_id = cleaned.set_index("Student_ID")
    assert by_id.loc["STU001", "Subject_Code"] == "CS201"
    assert by_id.loc["STU001", "Marks"] == 75.0
    assert pd.isna(by_id.loc["STU002", "Marks"])
    assert pd.isna(by_id.loc["STU003", "Marks"])
    assert pd.isna(by_id.loc["STU004", "Marks"])
    assert by_id.loc["STU005", "Marks"] == 0.0
    pd.testing.assert_frame_equal(raw, raw_copy)


def test_clean_marks_preserves_exact_max_marks_boundary():
    raw = pd.DataFrame(
        {
            "Student_ID": ["STU001"],
            "Subject_Code": ["CS201"],
            "Marks": [100],
            "Max_Marks": [100],
        }
    )

    cleaned = clean_marks(raw)

    assert cleaned["Marks"].iloc[0] == 100.0


@pytest.mark.parametrize(
    ("avg", "expected_grade", "expected_pass"),
    [
        (0.0, "F", "Fail"),
        (39.99, "F", "Fail"),
        (40.0, "E", "Pass"),
        (50.0, "D", "Pass"),
        (60.0, "C", "Pass"),
        (70.0, "B", "Pass"),
        (80.0, "A", "Pass"),
        (90.0, "A+", "Pass"),
        (100.0, "A+", "Pass"),
    ],
)
def test_build_student_summary_grade_and_pass_boundaries(
    avg, expected_grade, expected_pass
):
    students = pd.DataFrame({"Student_ID": ["STU001"], "Department": ["CSE"], "Semester": [3]})
    attendance = pd.DataFrame(
        {
            "Student_ID": ["STU001"],
            "Semester": [3],
            "Classes_Held": [100],
            "Classes_Attended": [80],
            "Attendance_Pct": [80.0],
        }
    )
    marks = pd.DataFrame(
        {"Student_ID": ["STU001"], "Subject_Code": ["CS201"], "Marks": [avg]}
    )

    summary = build_student_summary(students, attendance, marks)

    assert summary["Overall_Avg"].iloc[0] == avg
    assert summary["Grade"].iloc[0] == expected_grade
    assert summary["Pass_Fail"].iloc[0] == expected_pass


def test_build_student_summary_attendance_risk_categories_and_nan_marks():
    students = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002", "STU003", "STU004"],
            "Department": ["CSE", "ECE", "ME", "CSE"],
            "Semester": [3, 3, 3, 3],
        }
    )
    attendance = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002", "STU003"],
            "Semester": [3, 3, 3],
            "Classes_Held": [100, 100, 100],
            "Classes_Attended": [60, 74, 75],
            "Attendance_Pct": [60.0, 74.0, 75.0],
        }
    )
    marks = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU001", "STU002", "STU003"],
            "Subject_Code": ["CS201", "CS203", "CS201", "CS201"],
            "Marks": [40.0, np.nan, 80.0, 45.0],
        }
    )

    summary = build_student_summary(students, attendance, marks).set_index("Student_ID")

    assert len(summary) == 4
    # STU001: NaN mark skipped so Overall_Avg is 40.0, low attendance + <50 => At-risk
    assert summary.loc["STU001", "Overall_Avg"] == 40.0
    assert bool(summary.loc["STU001", "Low_Attendance"]) is True
    assert bool(summary.loc["STU001", "At_Risk"]) is True
    assert summary.loc["STU001", "Attendance_Category"] == "At-risk"

    # STU002: attendance 74 (<75) but avg 80 (>=50) => Low attendance only
    assert bool(summary.loc["STU002", "Low_Attendance"]) is True
    assert bool(summary.loc["STU002", "At_Risk"]) is False
    assert summary.loc["STU002", "Attendance_Category"] == "Low attendance only"

    # STU003: attendance exactly 75 is NOT low attendance
    assert bool(summary.loc["STU003", "Low_Attendance"]) is False
    assert bool(summary.loc["STU003", "At_Risk"]) is False
    assert summary.loc["STU003", "Attendance_Category"] == "Attendance >= 75%"

    # STU004: missing attendance and marks preserved by left join
    assert pd.isna(summary.loc["STU004", "Attendance_Pct"])
    assert pd.isna(summary.loc["STU004", "Overall_Avg"])
    assert summary.loc["STU004", "Pass_Fail"] == "Not Available"


def test_build_student_summary_all_nan_marks_is_not_available():
    students = pd.DataFrame(
        {"Student_ID": ["STU001", "STU002"], "Department": ["CSE", "ECE"], "Semester": [3, 3]}
    )
    attendance = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU002"],
            "Semester": [3, 3],
            "Classes_Held": [100, 100],
            "Classes_Attended": [80, 60],
            "Attendance_Pct": [80.0, 60.0],
        }
    )
    marks = pd.DataFrame(
        {
            "Student_ID": ["STU001", "STU001", "STU002"],
            "Subject_Code": ["CS201", "CS203", "CS201"],
            "Marks": [np.nan, np.nan, 35.0],
        }
    )

    summary = build_student_summary(students, attendance, marks).set_index("Student_ID")

    assert pd.isna(summary.loc["STU001", "Overall_Avg"])
    assert pd.isna(summary.loc["STU001", "Grade"])
    assert summary.loc["STU001", "Pass_Fail"] == "Not Available"
    assert summary.loc["STU002", "Pass_Fail"] == "Fail"


def test_pipeline_generates_clean_files():
    subprocess.run([sys.executable, str(ROOT / "python/generate_raw_data.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "python/clean_data.py")], check=True)
    clean = ROOT / "data/cleaned"
    summary = pd.read_csv(clean / "student_summary.csv")
    assert len(summary) == 150
    assert summary["Student_ID"].is_unique
    assert summary["Attendance_Pct"].dropna().between(0, 100).all()
    assert summary["Overall_Avg"].dropna().between(0, 100).all()
    assert summary["At_Risk"].sum() <= summary["Low_Attendance"].sum()
