"""Clean raw CSVs and create a student-level summary."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data/raw", ROOT / "data/cleaned"

DEPARTMENT_ALIASES = {
    "COMPUTER SCIENCE": "CSE",
    "MECHANICAL": "ME",
    "ELECTRONICS": "ECE",
}
GRADE_BINS = [-np.inf, 40, 50, 60, 70, 80, 90, np.inf]
GRADE_LABELS = ["F", "E", "D", "C", "B", "A", "A+"]


def clean_students(students: pd.DataFrame) -> pd.DataFrame:
    """Standardize student IDs and department codes, and drop duplicates."""
    df = students.copy()
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip().str.upper()
    df["Department"] = (
        df["Department"].astype(str).str.strip().str.upper().replace(DEPARTMENT_ALIASES)
    )
    return df.drop_duplicates(subset=["Student_ID"], keep="first")


def clean_attendance(attendance: pd.DataFrame) -> pd.DataFrame:
    """Recompute validated attendance percentages and drop duplicate rows."""
    df = attendance.copy()
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip().str.upper()
    for col in ["Classes_Held", "Classes_Attended", "Attendance_Pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    valid_counts = (
        df["Classes_Held"].gt(0)
        & df["Classes_Attended"].ge(0)
        & df["Classes_Attended"].le(df["Classes_Held"])
    )
    df["Attendance_Pct"] = np.where(
        valid_counts,
        df["Classes_Attended"] / df["Classes_Held"] * 100,
        np.nan,
    )
    df["Attendance_Pct"] = df["Attendance_Pct"].round(2)
    return df.drop_duplicates(subset=["Student_ID", "Semester"], keep="first")


def clean_marks(marks: pd.DataFrame) -> pd.DataFrame:
    """Standardize identifiers, nullify out-of-range marks, and deduplicate."""
    df = marks.copy()
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip().str.upper()
    df["Subject_Code"] = df["Subject_Code"].astype(str).str.strip().str.upper()
    df["Marks"] = pd.to_numeric(df["Marks"], errors="coerce")
    df["Max_Marks"] = pd.to_numeric(df["Max_Marks"], errors="coerce")
    df.loc[df["Marks"].lt(0) | df["Marks"].gt(df["Max_Marks"]), "Marks"] = np.nan
    return df.drop_duplicates(subset=["Student_ID", "Subject_Code"], keep="first")


def build_student_summary(
    students: pd.DataFrame, attendance: pd.DataFrame, marks: pd.DataFrame
) -> pd.DataFrame:
    """Merge cleaned tables into one student-level summary with derived KPIs."""
    summary = students.merge(attendance, on=["Student_ID", "Semester"], how="left")
    mark_summary = marks.pivot_table(
        index="Student_ID", columns="Subject_Code", values="Marks", aggfunc="mean"
    ).reset_index()
    mark_summary.columns.name = None

    summary = summary.merge(mark_summary, on="Student_ID", how="left")
    subject_cols = [c for c in mark_summary.columns if c != "Student_ID"]
    summary["Overall_Avg"] = summary[subject_cols].mean(axis=1).round(2)
    summary["Grade"] = pd.cut(
        summary["Overall_Avg"],
        bins=GRADE_BINS,
        labels=GRADE_LABELS,
        right=False,
    ).astype("string")
    summary["Pass_Fail"] = np.select(
        [summary["Overall_Avg"].isna(), summary["Overall_Avg"] >= 40],
        ["Not Available", "Pass"],
        default="Fail",
    )
    summary["Low_Attendance"] = summary["Attendance_Pct"] < 75
    summary["At_Risk"] = summary["Low_Attendance"] & (summary["Overall_Avg"] < 50)
    summary["Attendance_Category"] = np.select(
        [summary["At_Risk"], summary["Low_Attendance"]],
        ["At-risk", "Low attendance only"],
        default="Attendance >= 75%",
    )
    return summary


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    students = clean_students(pd.read_csv(RAW / "students.csv"))
    attendance = clean_attendance(pd.read_csv(RAW / "attendance.csv"))
    marks = clean_marks(pd.read_csv(RAW / "marks.csv"))
    summary = build_student_summary(students, attendance, marks)

    students.to_csv(CLEAN / "students.csv", index=False)
    attendance.to_csv(CLEAN / "attendance.csv", index=False)
    marks.to_csv(CLEAN / "marks.csv", index=False)
    summary.to_csv(CLEAN / "student_summary.csv", index=False)
    print("Cleaned files saved to", CLEAN)
    print("Students:", len(summary))
    print("Mean marks:", round(summary["Overall_Avg"].mean(), 2))
    print("Mean attendance:", round(summary["Attendance_Pct"].mean(), 2))
    print("Pass rate:", round(summary["Pass_Fail"].eq("Pass").mean() * 100, 2), "%")
    print("Low attendance:", int(summary["Low_Attendance"].sum()))
    print("At-risk:", int(summary["At_Risk"].sum()))


if __name__ == "__main__":
    main()
