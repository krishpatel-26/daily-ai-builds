# FusionGuard — Robust Robot Sensor Fusion Research Lab

**Day 056/365 · December 3, 2026**. Evaluates 1D navigation using GPS, wheel odometry and inertial acceleration, with dropout and injected GPS outliers.

## Implemented
A two-state (position and velocity) Kalman filter with scalar position and wheel velocity updates, covariance propagation, nine-sigma-square innovation gating, reproducible sensor faults, three baseline methods, 12 matched seeds, interactive replay and error diagnostics.

## Run
Python 3.11+, zero third-party packages.

```bash
python -m fusionguard.server
python -m unittest discover -s tests -v
```

Dashboard: http://127.0.0.1:4217 · API: `/api/report?seed=56`.

## Scientific limits
One-dimensional simplified state, Gaussian noise approximations, no orientation, lidar, camera, SLAM, ROS 2, moving obstacles, realistic bias estimation or real robotic safety validation. Do not use for autonomous control. This is educational robustness research, not a production sensor fusion stack.