# Hydrosense Kenya — Agent Notes

## Project
Numerical-methods capstone for irrigation scheduling in Kenya. Combines root-finding, linear systems, simulation, and optimization on crop/soil/weather data.

## Structure
- `src/` — standalone Python modules (no `__init__.py`, no package install). Import directly: `from src.numerical_methods import …`
- `tests/` — pytest suite. Run with `pytest tests/` from repo root.
- `notebooks/` — six leveled Jupyter notebooks (Level 1–6) that walk through problem framing → final integration. These are the primary executable documentation.
- `data/raw/` — three source CSVs: `crop_zone_parameters.csv`, `soil_sensor_data.csv`, `weather_daily.csv`
- `data/processed/` — `cleaned_irrigation_dataset.csv` (output of `src/data_cleaning.py`)
- `reports/` — final PDF report and slides (not executable)

## Commands
- **Install deps:** `pip install -r requirements.txt` (currently empty — populate before adding libraries)
- **Run tests:** `pytest tests/`
- **Run a single test file:** `pytest tests/test_root_finding.py`
- **Run notebooks:** `jupyter notebook notebooks/`

## Gotchas
- No `__init__.py` in `src/` or `tests/` — do not assume package-relative imports work without adding them.
- No `conftest.py`, no fixtures — tests are currently empty stubs.
- No CI, no linter, no formatter, no typechecker configured yet.
- CSV data paths in code should be relative to repo root (e.g. `data/raw/weather_daily.csv`).
