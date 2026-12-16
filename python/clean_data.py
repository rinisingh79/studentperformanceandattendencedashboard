"""Clean raw CSVs and create a student-level summary."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data/raw", ROOT / "data/cleaned"
CLEAN.mkdir(parents=True, exist_ok=True)

def main():
    students = pd.read_csv(RAW / "students.csv")
    attendance = pd.read_csv(RAW / "attendance.csv")
    marks = pd.read_csv(RAW / "marks.csv")

    students["Student_ID"] = students["Student_ID"].astype(str).str.strip().str.upper()
    students["Department"] = students["Department"].astype(str).str.strip().str.upper()
    students["Department"] = students["Department"].replace({
        "COMPUTER SCIENCE": "CSE",
        "MECHANICAL": "ME",
        "ELECTRONICS": "ECE"
    })
    students = students.drop_duplicates(subset=["Student_ID"], keep="first")

    attendance["Student_ID"] = attendance["Student_ID"].astype(str).str.strip().str.upper()
    for col in ["Classes_Held", "Classes_Attended", "Attendance_Pct"]:
        attendance[col] = pd.to_numeric(attendance[col], errors="coerce")
    valid_counts = (
        attendance["Classes_Held"].gt(0)
        & attendance["Classes_Attended"].ge(0)
        & attendance["Classes_Attended"].le(attendance["Classes_Held"])
    )
    attendance["Attendance_Pct"] = np.where(
        valid_counts,
        attendance["Classes_Attended"] / attendance["Classes_Held"] * 100,
        np.nan
    )
    attendance["Attendance_Pct"] = attendance["Attendance_Pct"].round(2)
    attendance = attendance.drop_duplicates(subset=["Student_ID", "Semester"], keep="first")

    marks["Student_ID"] = marks["Student_ID"].astype(str).str.strip().str.upper()
    marks["Subject_Code"] = marks["Subject_Code"].astype(str).str.strip().str.upper()
    marks["Marks"] = pd.to_numeric(marks["Marks"], errors="coerce")
    marks["Max_Marks"] = pd.to_numeric(marks["Max_Marks"], errors="coerce")
    marks.loc[
        marks["Marks"].lt(0) | marks["Marks"].gt(marks["Max_Marks"]), "Marks"
    ] = np.nan
    marks = marks.drop_duplicates(subset=["Student_ID", "Subject_Code"], keep="first")

    summary = (
        marks.pivot_table(index="Student_ID", columns="Subject_Code", values="Marks", aggfunc="mean")
        .reset_index()
    )
    summary.columns.name = None
    subject_cols = [c for c in summary.columns if c != "Student_ID"]
    summary["Overall_Avg"] = summary[subject_cols].mean(axis=1).round(2)
    summary["Grade"] = pd.cut(
        summary["Overall_Avg"],
        bins=[-np.inf, 40, 50, 60, 70, 80, 90, np.inf],
        labels=["F", "E", "D", "C", "B", "A", "A+"],
        right=False
    ).astype("string")
    summary["Pass_Fail"] = np.where(summary["Overall_Avg"] >= 40, "Pass", "Fail")

    summary = students.merge(attendance, on=["Student_ID", "Semester"], how="left")
    mark_summary = (
        marks.pivot_table(index="Student_ID", columns="Subject_Code", values="Marks", aggfunc="mean")
        .reset_index()
    )
    mark_summary.columns.name = None
    summary = summary.merge(mark_summary, on="Student_ID", how="left")
    subject_cols = [c for c in mark_summary.columns if c != "Student_ID"]
    summary["Overall_Avg"] = summary[subject_cols].mean(axis=1).round(2)
    summary["Grade"] = pd.cut(
        summary["Overall_Avg"],
        bins=[-np.inf, 40, 50, 60, 70, 80, 90, np.inf],
        labels=["F", "E", "D", "C", "B", "A", "A+"],
        right=False
    ).astype("string")
    summary["Pass_Fail"] = np.where(summary["Overall_Avg"] >= 40, "Pass", "Fail")
    summary["Low_Attendance"] = summary["Attendance_Pct"] < 75
    summary["At_Risk"] = summary["Low_Attendance"] & (summary["Overall_Avg"] < 50)
    summary["Attendance_Category"] = np.select(
        [summary["At_Risk"], summary["Low_Attendance"]],
        ["At-risk", "Low attendance only"],
        default="Attendance >= 75%"
    )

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
