from pathlib import Path
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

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
