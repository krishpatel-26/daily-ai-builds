# Day 070/365 — VisionGauge + FaultTrace

Two runnable Python engineering prototypes with a local web dashboard, JSON APIs, Windows launcher, synthetic inputs and regression tests.

## VisionGauge
Fits a **2D affine pixel-to-workspace transform** using at least three non-collinear point correspondences. It reports residual RMSE, transforms measurement coordinates, and checks a simulated measured length against an engineering target and tolerance. It does not read camera images, detect edges, calibrate lens distortion, or qualify industrial metrology accuracy.

## FaultTrace
Clusters supplied timestamped industrial alarm events into incident windows, ranks observed alarm codes by severity and frequency, and flags missing source references, malformed entries and time-order problems. Rankings are **candidate symptoms, not proven physical root causes**. No machine connectivity exists.

## Run
On Windows double-click `start_windows.bat` in this folder, or run `python app.py`. Open http://127.0.0.1:4270.

## Test
`python -m unittest discover -s tests -v`

## Endpoints
GET /api/health, GET /api/demo; POST /api/calibrate, /api/measure, /api/alarms.

Synthetic data only. Do not use as a certified robot safety system, camera inspection approval or real production diagnostic.
