# ArmForge — Robot Motion Planning Lab

Day 057/365. Two-link planar arm: analytical forward/inverse kinematics, circle/segment collision checks, toroidal joint-space A*, interpolated motion validation, baseline direct interpolation, and a browser replay.

Python 3.11+, no external dependencies:

```bash
python -m armforge.server
python -m unittest discover -s tests -v
```

Open http://127.0.0.1:4218. Read-only API: `/api/report?seed=57`.

**Limitations:** 2D kinematics; coarse configuration-space grid; static circle obstacles; no torque, robot geometry, joint limits or physical safety. Shuffled task order across seeds is not independently randomized geometry. This is research visualization, not hardware control.
