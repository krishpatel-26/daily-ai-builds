# Day 077 — CellSense

Two local-first engineering tools for industrial robotic cells.

## 01 — WeldGuard: Process Anomaly Monitor
A streaming, explainable monitor for welding-cell telemetry. It uses a rolling median/MAD baseline, engineering limits, persistence rules, and explicit sensor-quality checks. It emits reviewable events rather than claiming to certify weld quality.

## 02 — CellFlow: Discrete-Event Cycle-Time Twin
A deterministic simulator for serial stations, robot handling, buffers, downtime, and shift demand. It reports throughput, station utilization, waiting, bottleneck contribution, and sensitivity to cycle-time changes.

## Run
Python 3.11+, standard library only.

```bash
cd day-077
python -m unittest discover -s tests -v
python weldguard.py examples/weld_telemetry.csv
python cellflow.py examples/cell_config.json
```

## Engineering boundaries
All included data is synthetic. WeldGuard detects statistical/process deviations; it does not infer metallurgical weld integrity or replace destructive/NDT inspection, safety PLCs, or a qualified welding procedure. CellFlow is a planning approximation: validate routing, PLC timestamps, blocking/starving, robot reachability, and real downtime distributions before using it for production commitments. No hardware validation is claimed.
