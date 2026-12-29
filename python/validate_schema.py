"""Schema validation checks for cleaned student CSV exports."""
from pathlib import Path
import pandas as pd

REQUIRED_SCHEMAS = {
    "students.csv": {"Student_ID", "Student_Name", "Department", "Semester"},
    "attendance.csv": {"Student_ID", "Semester", "Classes_Held", "Classes_Attended", "Attendance_Pct"},
    "marks.csv": {"Student_ID", "Subject_Code", "Marks", "Max_Marks"},
    "student_summary.csv": {
        "Student_ID",
        "Department",
        "Attendance_Pct",
        "Overall_Avg",
        "Grade",
        "Pass_Fail",
        "Low_Attendance",
        "At_Risk",
        "Attendance_Category",
    },
}


def validate_cleaned_directory(clean_dir: Path) -> list[str]:
    """Return a list of schema/data issues found inside clean_dir (empty if valid)."""
    errors: list[str] = []
    for filename, required_cols in REQUIRED_SCHEMAS.items():
        path = clean_dir / filename
        if not path.exists():
            errors.append(f"Missing required file: {filename}")
            continue
        df = pd.read_csv(path)
        missing = sorted(required_cols - set(df.columns))
        if missing:
            errors.append(f"{filename} missing columns: {', '.join(missing)}")
            continue
        if df.empty:
            errors.append(f"{filename} is empty")
        if filename in {"students.csv", "student_summary.csv"} and not df["Student_ID"].is_unique:
            errors.append(f"{filename} contains duplicate Student_ID values")
        if filename == "student_summary.csv":
            invalid_pf = set(df["Pass_Fail"].dropna().unique()) - {"Pass", "Fail", "Not Available"}
            if invalid_pf:
                errors.append(f"{filename} has invalid Pass_Fail values: {sorted(invalid_pf)}")
    return errors


def main():
    root = Path(__file__).resolve().parents[1]
    errors = validate_cleaned_directory(root / "data" / "cleaned")
    if errors:
        for err in errors:
            print("ERROR:", err)
        raise SystemExit(1)
    print("All cleaned CSV schemas validated successfully.")


if __name__ == "__main__":
    main()
