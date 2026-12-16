"""Generate a reproducible synthetic student/attendance/marks dataset.

Run from repository root:
    python python/generate_raw_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

n = 150
ids = [f"STU{i:03d}" for i in range(1, n + 1)]
departments = (["CSE"] * 60) + (["ECE"] * 50) + (["ME"] * 40)
rng.shuffle(departments)

students = pd.DataFrame({
    "Student_ID": ids,
    "Student_Name": [f"Student {i:03d}" for i in range(1, n + 1)],
    "Gender": rng.choice(["Female", "Male", "Other"], n, p=[0.48, 0.49, 0.03]),
    "Department": departments,
    "Semester": 3,
    "Section": rng.choice(["A", "B", "C"], n),
    "Email": [f"student{i:03d}@example.edu" for i in range(1, n + 1)]
})

# Attendance is correlated with latent academic engagement, but this is
# synthetic association only and must not be interpreted causally.
engagement = rng.normal(0, 1, n)
attendance_pct = np.clip(79 + 8.5 * engagement + rng.normal(0, 7, n), 42, 100)
classes_held = rng.integers(70, 91, n)
classes_attended = np.rint(classes_held * attendance_pct / 100).astype(int)
attendance_pct = classes_attended / classes_held * 100
attendance = pd.DataFrame({
    "Student_ID": ids,
    "Semester": 3,
    "Classes_Held": classes_held,
    "Classes_Attended": classes_attended,
    "Attendance_Pct": attendance_pct.round(2)
})

subjects = {
    "CS201": ("Data Structures", 64),
    "CS203": ("Database Systems", 65),
    "MA201": ("Engineering Mathematics", 57),
    "EC201": ("Digital Electronics", 60),
    "HS201": ("Professional Communication", 70),
}
base = rng.normal(0, 10, n) + engagement * 5
rows = []
for code, (name, mean) in subjects.items():
    marks = np.clip(mean + base + rng.normal(0, 7, n), 0, 100)
    for sid, mark in zip(ids, marks):
        rows.append({
            "Student_ID": sid,
            "Subject_Code": code,
            "Subject_Name": name,
            "Marks": round(float(mark), 2),
            "Max_Marks": 100
        })
marks = pd.DataFrame(rows)

# Plant documented data-quality issues in the raw layer.
students = pd.concat([students, students.iloc[[0]]], ignore_index=True)  # duplicate
students.loc[students["Student_ID"] == "STU002", "Department"] = "Computer Science"
students.loc[students["Student_ID"] == "STU003", "Department"] = "Mechanical"
attendance.loc[attendance["Student_ID"] == "STU004", "Attendance_Pct"] = 101.0
attendance.loc[attendance["Student_ID"] == "STU005", "Classes_Attended"] = attendance.loc[
    attendance["Student_ID"] == "STU005", "Classes_Held"
].iloc[0] + 2
marks = pd.concat([marks, marks.iloc[[0]]], ignore_index=True)  # duplicate
marks.loc[(marks["Student_ID"] == "STU105") & (marks["Subject_Code"].isin(["CS201", "EC201"])), "Marks"] = np.nan
marks.loc[(marks["Student_ID"] == "STU106") & (marks["Subject_Code"] == "MA201"), "Marks"] = -5
marks.loc[(marks["Student_ID"] == "STU107") & (marks["Subject_Code"] == "HS201"), "Marks"] = 105
marks.loc[(marks["Student_ID"] == "STU108") & (marks["Subject_Code"] == "CS203"), "Subject_Code"] = " cs203 "

students.to_csv(RAW / "students.csv", index=False)
attendance.to_csv(RAW / "attendance.csv", index=False)
marks.to_csv(RAW / "marks.csv", index=False)
print(f"Generated raw files in {RAW}")
