# Day 079 — AMR Sentinel
## Sensor-health diagnostics and localization-readiness monitor

AMR Sentinel is a dependency-free Python prototype that evaluates synthetic ROS-style telemetry from an autonomous mobile robot. It checks whether LiDAR, IMU and wheel-odometry streams look healthy enough to support localization and navigation.

### Diagnostics
- Topic freshness: flags stale or missing sensor updates using timestamps and configured limits.
- LiDAR quality: checks minimum range-sample count and valid-return ratio.
- IMU plausibility: checks acceleration and angular-rate magnitudes against configurable limits.
- Odometry plausibility: detects implausible position jumps and non-monotonic timestamps.
- Readiness decision: reports each diagnostic, an overall status and actionable reasons.

### Run
Requires Python 3.11+; standard library only.

```bash
python sentinel.py examples/healthy_telemetry.json
python sentinel.py examples/degraded_telemetry.json
python -m unittest discover -s tests -v
```

### Input format
The JSON input contains a `now` timestamp, thresholds and one snapshot for each sensor stream. LiDAR ranges are represented as metres; IMU values use m/s² and rad/s; odometry positions use metres. The examples are synthetic and are not captured from a real robot.

### Important limitations
- This is a rule-based diagnostic demonstrator, not a certified safety function or a localization estimator.
- It does not subscribe to ROS 2 topics, estimate covariance, synchronize hardware clocks or validate sensor calibration.
- Thresholds must be derived from the actual sensor datasheets, mounting, vehicle dynamics and site conditions.
- A healthy report does not prove that an AMR is safe to move. Keep safety-rated scanners, E-stops, protective fields, PLC interlocks and validated navigation controls independent.

### Engineering extensions
1. Add ROS 2 subscriptions and message-age monitoring.
2. Track rolling statistics and sensor dropout rates over time.
3. Compare IMU yaw-rate with odometry yaw-rate.
4. Publish diagnostics to a dashboard and log events for commissioning.
5. Validate thresholds using recorded bag files and controlled fault injection.

**Status:** offline software prototype with synthetic telemetry; no live ROS 2 or hardware integration claimed.
