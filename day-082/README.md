# Day 082 — RouteGuard
## AMR route execution health monitor

RouteGuard is a dependency-free Python prototype for monitoring an AMR's Nav2 mission telemetry. It evaluates route progress, cross-track deviation, heartbeat freshness and navigation status, then classifies the mission as monitoring, recovery-required, aborted or completed.

### What it checks
- Stale robot/controller heartbeat using the reported heartbeat age.
- Excessive cross-track error from the planned route.
- Stalled progress over a configurable time window.
- Nav2 terminal failure and successful completion.
- Bounded recovery attempts before escalation to abort.
- Timestamp ordering and input validity.

### Run
Requires Python 3.11+; standard library only.

```bash
python routeguard.py examples/healthy_route.json
python routeguard.py examples/stalled_route.json
python -m unittest discover -s tests -v
```

### Input conventions
- Time and heartbeat age: seconds.
- Remaining route distance and cross-track error: metres.
- Samples are ordered telemetry snapshots with monotonic timestamps.
- Nav2 status is one of: ACTIVE, SUCCEEDED, FAILED.

### Engineering boundaries
- This is an offline supervisory diagnostic prototype using synthetic telemetry.
- It does not publish ROS 2 messages, command Nav2, operate a PLC or control robot motion.
- It is not a safety-rated function. Emergency stops, protective fields and safety interlocks must remain in an independently validated safety system.
- Thresholds require commissioning against the robot, localization stack, route geometry and site operating conditions.

### Next steps
1. Subscribe to timestamped Nav2 action feedback and localization telemetry.
2. Add map-frame transform and covariance-quality checks.
3. Publish diagnostic states to a PLC-facing supervisory interface with explicit acknowledgement and timeout handling.
4. Validate recovery policies in simulation and controlled commissioning trials.

**Status:** offline prototype; no live ROS 2 or PLC integration claimed.
