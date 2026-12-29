"""Summary statistics and correlation analysis for cleaned student data."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_SUMMARY = ROOT / "data" / "cleaned" / "student_summary.csv"
DEFAULT_SUBJECTS = ["CS201", "CS203", "MA201", "EC201", "HS201"]


def compute_overall_stats(df: pd.DataFrame) -> dict:
    """Return high-level cohort metrics from a cleaned student summary table."""
    if df.empty:
        return {
            "students": 0,
            "mean_marks": None,
            "median_marks": None,
            "mean_attendance": None,
            "pass_rate_pct": None,
            "low_attendance_count": 0,
            "at_risk_count": 0,
            "low_attendance_only_count": 0,
            "incomplete_marks_count": 0,
            "attendance_marks_corr": None,
        }

    subjects = [c for c in DEFAULT_SUBJECTS if c in df.columns]
    incomplete = int(df[subjects].isna().any(axis=1).sum()) if subjects else 0
    low_att = df["Attendance_Pct"] < 75
    at_risk = low_att & (df["Overall_Avg"] < 50)
    corr_df = df[["Attendance_Pct", "Overall_Avg"]].dropna()
    corr = (
        round(float(corr_df["Attendance_Pct"].corr(corr_df["Overall_Avg"])), 3)
        if len(corr_df) >= 2 and corr_df["Attendance_Pct"].nunique() > 1 and corr_df["Overall_Avg"].nunique() > 1
        else None
    )

    return {
        "students": int(len(df)),
        "mean_marks": round(float(df["Overall_Avg"].mean()), 2) if df["Overall_Avg"].notna().any() else None,
        "median_marks": round(float(df["Overall_Avg"].median()), 2) if df["Overall_Avg"].notna().any() else None,
        "mean_attendance": round(float(df["Attendance_Pct"].mean()), 2) if df["Attendance_Pct"].notna().any() else None,
        "pass_rate_pct": round(float(df["Pass_Fail"].eq("Pass").mean() * 100), 2),
        "low_attendance_count": int(low_att.sum()),
        "at_risk_count": int(at_risk.sum()),
        "low_attendance_only_count": int((low_att & ~at_risk).sum()),
        "incomplete_marks_count": incomplete,
        "attendance_marks_corr": corr,
    }


def compute_department_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate student count, mean marks, and mean attendance by department."""
    if df.empty:
        return pd.DataFrame(
            columns=["Department", "Students", "Mean_Marks", "Mean_Attendance"]
        )

    grouped = (
        df.groupby("Department", as_index=False)
        .agg(
            Students=("Student_ID", "count"),
            Mean_Marks=("Overall_Avg", "mean"),
            Mean_Attendance=("Attendance_Pct", "mean"),
        )
        .sort_values("Department")
        .reset_index(drop=True)
    )
    grouped["Mean_Marks"] = grouped["Mean_Marks"].round(2)
    grouped["Mean_Attendance"] = grouped["Mean_Attendance"].round(2)
    return grouped


def compute_subject_summary(df: pd.DataFrame, subject_codes: list[str] | None = None) -> pd.DataFrame:
    """Compute mean, min, max, and missing count for each subject column."""
    codes = subject_codes if subject_codes is not None else [c for c in DEFAULT_SUBJECTS if c in df.columns]
    rows = []
    for code in codes:
        if code not in df.columns:
            continue
        series = df[code]
        has_values = series.notna().any()
        rows.append(
            {
                "Subject_Code": code,
                "Mean": round(float(series.mean()), 2) if has_values else None,
                "Min": round(float(series.min()), 2) if has_values else None,
                "Max": round(float(series.max()), 2) if has_values else None,
                "Missing_Count": int(series.isna().sum()),
            }
        )
    return pd.DataFrame(rows)


def main():
    if not CLEAN_SUMMARY.exists():
        raise FileNotFoundError(
            f"Cleaned summary not found at {CLEAN_SUMMARY}. Run python/clean_data.py first."
        )
    df = pd.read_csv(CLEAN_SUMMARY)
    print("=== Overall Cohort Stats ===")
    for key, value in compute_overall_stats(df).items():
        print(f"  {key}: {value}")
    print("\n=== Department Summary ===")
    print(compute_department_summary(df).to_string(index=False))
    print("\n=== Subject Summary ===")
    print(compute_subject_summary(df).to_string(index=False))


if __name__ == "__main__":
    main()
