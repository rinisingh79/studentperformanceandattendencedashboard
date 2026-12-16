# Prompt for Google Antigravity

Open this repository folder in Antigravity and paste the following prompt:

> Build and finish the **Student Performance and Attendance Dashboard** in this
> existing GitHub repository. First inspect the entire repository and preserve
> existing files and the prepared report in `docs/`. Follow the report's scope:
> one synthetic Semester 3 cohort of 150 students, CSE/ECE/ME, five shared
> subjects (CS201, CS203, MA201, EC201, HS201), Python/Pandas cleaning and EDA,
> Oracle SQL/PLSQL, Excel/Power BI guidance, and a Streamlit + Plotly dashboard.
>
> The business rules must be consistent everywhere:
> - overall average is the mean of valid subject marks; missing scores are skipped;
> - pass if overall average >= 40;
> - low attendance if attendance percentage < 75;
> - at-risk if attendance < 75 AND overall average < 50;
> - never count all low-attendance students as at-risk.
>
> Start by running `python python/generate_raw_data.py` and
> `python python/clean_data.py`. Inspect the generated CSVs. Then run tests with
> `pytest -q`. Fix errors before moving on.
>
> Improve the existing `dashboard.py` into a polished responsive dashboard.
> Use a clean white finance/education analytics style, navy headings, blue and
> purple accents, readable KPI cards, sidebar filters, department and subject
> charts, attendance-vs-marks scatter, pass/fail chart, attendance categories,
> searchable student table, incomplete-marks toggle, and CSV export. Do not
> hardcode KPI values: calculate them from the selected data and filters.
>
> Complete the project documentation: update README with exact setup/run
> commands, data dictionary, KPI definitions, project screenshots section,
> Oracle import instructions, Power BI page plan and limitations. Keep the
> report and application honest: the CSV generator currently creates synthetic
> demo records; do not claim that a generated dataset reproduces exact report
> figures unless you run the pipeline and verify every figure. If figures differ,
> report the actual output and clearly explain the difference.
>
> Add a Power BI guide with a star-schema/model relationship explanation and
> DAX measures for student count, average marks, average attendance, pass rate,
> low-attendance count and at-risk count. Add an Excel guide with PivotTable and
> formula instructions. Add Oracle SQL scripts for tables, constraints, views,
> KPI queries and grade function.
>
> Finally run the app, check all filters and charts, fix all errors, and provide
> a concise completion summary listing files changed, commands tested, and
> anything that still requires manual work. Do not push to GitHub unless I
> explicitly ask you to.
