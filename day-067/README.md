# Day 067/365 — GripCheck + RevisionRadar

Two runnable, Python-standard-library engineering builds.

**GripCheck** performs a preliminary mass, design-margin, center-of-mass offset, and simplified gravity-moment screen for robot tooling. All calculations are illustrative; actual OEM wrist moments, inertia tensors, dynamics, tool-center-point, end-effector, and protective system require independent qualified validation.

**RevisionRadar** compares two user-supplied collections of structured engineering fields, preserves page-source strings, flags changes, additions, deletions, ambiguous duplicates, and missing source evidence. It does not autonomously read PDF files.

## Run
On Windows double-click `start_windows.bat`. Alternatively run `python app.py` from this directory, then open http://127.0.0.1:4267.

## Tests
Run `python -m unittest discover -s tests -v`.

## APIs
GET /api/health, GET /api/demo; POST /api/grip, /api/sweep, /api/diff, /api/delta, /api/citations. All POST routes use JSON.

## Notes
All samples are synthetic. Not a machine safety system, robot load chart, or document OCR engine.
