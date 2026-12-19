# Day 071/365 — ShiftFlow + SensorVote

Two functional, deterministic Python engineering prototypes, with a local browser dashboard, JSON API, Windows launcher, synthetic datasets and automated regression tests.

## ShiftFlow — three-shift production capacity planning
Models scheduled time, breaks, assumed downtime, fixed cycle time and good-part yield, allowing 1–3 shift comparisons. Reports produced cycles, good parts, rejected parts, modeled availability and estimated production hours.

## SensorVote — redundant sensor consistency auditing
Checks two to eight hypothetical digital sensors for agreement, health, timestamp freshness, missing source references and unknown states. Supports strict unanimity and majority comparison with conservative review flags for disagreement.

## Run locally
On Windows run `start_windows.bat` from this folder. Or execute `python app.py`. Open http://127.0.0.1:4271.

## Run tests
`python -m unittest discover -s tests -v`

## API
GET /api/health and GET /api/demo; POST /api/shift, /api/shift-plan, /api/shift-compare, /api/savings, /api/sensors and /api/sensor-batch.

## Scope
Both builds use synthetic data. ShiftFlow is not real-world production OEE measurement. SensorVote must never act as a safety-rated protective device, interlock, or permission for robot motion. No trained machine-learning model or paid APIs are used.
