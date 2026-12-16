# Student Performance and Attendance Dashboard

A data analytics project that combines semester attendance and subject marks to
summarise academic performance, identify attendance shortages, and highlight
students who may need academic support.

## Project overview

This project is based on a **synthetic cohort of 150 Semester 3 students** across
three departments: Computer Science and Engineering (CSE), Electronics and
Communication Engineering (ECE), and Mechanical Engineering (ME).

The analysis covers five shared subjects:

| Code | Subject |
|---|---|
| CS201 | Data Structures |
| CS203 | Database Systems |
| MA201 | Engineering Mathematics |
| EC201 | Digital Electronics |
| HS201 | Professional Communication |

The project report records the following results from the cleaned dataset:

| KPI | Result |
|---|---:|
| Students | 150 |
| Mean overall marks | 63.15 |
| Median overall marks | 64.85 |
| Mean attendance | 79.88% |
| Pass under project rule | 137 / 150 (91.33%) |
| Attendance below 75% | 22 |
| At-risk students | 15 |
| Low attendance, not at-risk | 7 |
| Incomplete mark records | 6 |
| Attendance/marks Pearson correlation | 0.668 |

**Important:** These are results for the synthetic project dataset, not real
college student records. The pass threshold of 40 and at-risk definition below
are project conventions, not official college policy.

## Business rules

- Overall average = mean of valid subject marks; missing marks are skipped.
- Pass = overall average greater than or equal to 40.
- Low attendance = attendance percentage below 75%.
- At-risk = attendance below 75% **and** overall average below 50%.
- Grade bands: A+ (90+), A (80–89.99), B (70–79.99), C (60–69.99),
  D (50–59.99), E (40–49.99), F (below 40).
- Missing and invalid marks are kept as null; they are not replaced by zero.

## Technology stack

- Python, Pandas, NumPy
- Jupyter Notebook
- Matplotlib and Plotly
- Streamlit
- Oracle SQL / PL/SQL
- Microsoft Excel
- Power BI Desktop / DAX

## Repository structure

```text
student-performance-attendance-dashboard/
├── assets/                 # Architecture and dashboard images
├── dashboard/              # Streamlit application
├── data/
│   ├── raw/                # Original generated CSV files (not included yet)
│   └── cleaned/            # Validated CSV files (not included yet)
├── docs/
│   ├── Project_Report.pdf
│   └── Project_Report.docx
├── excel/                  # Excel workbook and instructions
├── notebooks/              # Cleaning and EDA notebooks
├── powerbi/                # Power BI model, DAX and PBIX files
├── python/                 # Data generation, cleaning and analysis scripts
├── sql/                    # Oracle DDL, views, queries and PL/SQL
├── tests/                  # Data validation tests
├── .gitignore
├── README.md
└── requirements.txt
```

## Workflow

1. Generate or place the raw CSV files in `data/raw/`.
2. Clean and validate student, attendance and marks data.
3. Save the validated files in `data/cleaned/`.
4. Run exploratory analysis and create the student-level summary.
5. Open the Streamlit dashboard using the cleaned CSV files.
6. Optionally import the cleaned data into Oracle, Excel and Power BI.
7. Compare KPI totals across tools using the same business rules.

## Expected data files

The report describes these files:

| File | Expected grain |
|---|---|
| `students.csv` | One row per student |
| `attendance.csv` | One semester attendance row per student |
| `marks.csv` | One row per student and subject |
| `student_summary.csv` | One analysis row per student |

Expected key columns include `Student_ID`, `Department`, `Semester`,
`Classes_Held`, `Classes_Attended`, `Attendance_Pct`, `Subject_Code`, `Marks`
and `Max_Marks`.

The repository now includes a reproducible synthetic data generator, cleaning
pipeline, Streamlit dashboard, Oracle SQL starter script and a validation test.
The generated sample is a fresh reproducible demo dataset; run the pipeline and
verify its computed metrics before claiming it reproduces every numeric result
in the prepared report.

## Setup

Use Python 3.10 or later.

```bash
git clone <your-repository-url>
cd student-performance-attendance-dashboard

python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the sample pipeline and launch the dashboard from the repository root:

```bash
python python/generate_raw_data.py
python python/clean_data.py
streamlit run dashboard.py
```

Run validation tests:

```bash
pytest -q
```

## Dashboard features described in the report

- Department multi-select filter
- Attendance-status filter
- KPI cards for student count, average marks, attendance, pass percentage,
  low-attendance count and at-risk count
- Department and subject comparison charts
- Attendance-versus-marks scatter plot
- Pass/fail chart and attendance-category chart
- Searchable student table
- Incomplete-marks filter
- Highlighting for low-attendance and at-risk students


## Current generated sample output

The included seeded generator currently produces these values when the pipeline
is run locally (they are **not** the exact figures in the separately prepared
report): 150 students, mean marks 62.23, mean attendance 78.27%, pass rate
98.00%, 57 students below 75% attendance and 18 at-risk students. The report's
published values (63.15, 79.88%, 91.33%, 22 and 15) describe its earlier dataset.
Use Antigravity to reconcile the generator/data with the report before final
submission, or update the report to the verified outputs of the included code.

## Key findings

- Engineering Mathematics has the lowest subject mean (56.87).
- Professional Communication has the highest subject mean (69.83).
- Department mean marks are close: CSE 62.53, ECE 63.89 and ME 63.24.
- The 22 students below 75% attendance must be kept distinct from the
  15-student at-risk subset.
- The Pearson correlation of 0.668 indicates association, not causation.

## Limitations

- The cohort is synthetic.
- Attendance is a semester summary, not daily attendance.
- All departments share the same five subjects for comparison.
- The pass mark is a project-defined threshold.
- Correlation does not establish that attendance causes academic performance.

## Documentation

See [`docs/Project_Report.pdf`](docs/Project_Report.pdf) for the report and
[`docs/Project_Report.docx`](docs/Project_Report.docx) for the editable version.

## Suggested next additions

- Add the original raw and cleaned CSV files.
- Add the Python generation, cleaning and EDA notebooks/scripts.
- Add the Streamlit application source.
- Add Oracle SQL scripts and validation queries.
- Add the Excel workbook and Power BI `.pbix` file.
- Add dashboard screenshots and a short demo video.

## Academic note

Use anonymised records only if replacing the synthetic dataset with real
student information. Obtain appropriate permission before publishing or
sharing any real student data.
