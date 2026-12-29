# Contributing

Thank you for helping improve the Student Performance and Attendance Dashboard.

## Workflow

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   pip install -r requirements.txt
   ```
2. Keep transformations modular inside `python/` with unit tests under `tests/`.
3. Preserve synthetic dataset conventions (`Pass_Fail` uses `Not Available` when
   `Overall_Avg` is missing; invalid marks stay `NaN` rather than `0`).
4. Run validation checks before opening a pull request:
   ```bash
   python python/validate_schema.py
   pytest -v
   ```
