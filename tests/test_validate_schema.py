from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from validate_schema import validate_cleaned_directory  # noqa: E402


def test_validate_cleaned_directory_passes_on_repo_data():
    assert validate_cleaned_directory(ROOT / "data" / "cleaned") == []


def test_validate_cleaned_directory_detects_missing_file_and_bad_pass_fail(tmp_path):
    errors = validate_cleaned_directory(tmp_path)
    assert len(errors) == 4

    pd.DataFrame(
        {"Student_ID": ["S1", "S1"], "Student_Name": ["A", "B"], "Department": ["CSE", "CSE"], "Semester": [3, 3]}
    ).to_csv(tmp_path / "students.csv", index=False)
    pd.DataFrame(
        {"Student_ID": ["S1"], "Semester": [3], "Classes_Held": [10], "Classes_Attended": [8], "Attendance_Pct": [80.0]}
    ).to_csv(tmp_path / "attendance.csv", index=False)
    pd.DataFrame(
        {"Student_ID": ["S1"], "Subject_Code": ["CS201"], "Marks": [50], "Max_Marks": [100]}
    ).to_csv(tmp_path / "marks.csv", index=False)
    pd.DataFrame(
        {
            "Student_ID": ["S1"],
            "Department": ["CSE"],
            "Attendance_Pct": [80.0],
            "Overall_Avg": [50.0],
            "Grade": ["D"],
            "Pass_Fail": ["UNKNOWN"],
            "Low_Attendance": [False],
            "At_Risk": [False],
            "Attendance_Category": ["Attendance >= 75%"],
        }
    ).to_csv(tmp_path / "student_summary.csv", index=False)

    errors = validate_cleaned_directory(tmp_path)
    assert any("duplicate Student_ID" in e for e in errors)
    assert any("invalid Pass_Fail" in e for e in errors)
