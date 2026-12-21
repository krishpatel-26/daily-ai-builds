# Day 072/365 — AMR MissionLab + InterlockProof

Two runnable, deterministic engineering prototypes with interactive localhost dashboard, JSON API, sample data, 27 automated unit tests and a Windows launcher.

**AMR MissionLab** screens simplified AMR route length, mission time, battery energy, payload and speed conditions. Assumes straight-line point-to-point motion and does not include obstacles, localization uncertainty or physical robot controls.

**InterlockProof** audits synthetic CNC/robot process signal events for selected prerequisites, timestamp gaps and I/O mapping problems. It is not safety-rated, and does not communicate with PLCs or industrial actuators.

## Run
Double-click `start_windows.bat` on Windows or execute `python app.py`. Visit http://127.0.0.1:4272 .

## Automated tests
`python -m unittest discover -s tests -v`

## API
GET `/api/health`, `/api/demo`; POST `/api/mission`, `/api/mission-compare`, `/api/trace`, `/api/mapping`.

Demo data is synthetic, and no paid APIs or third-party Python dependencies are required. Physical implementation requires an independently validated risk assessment, industrial safety controls and site-specific commissioning.
