# Day 081 — DockSense
## AMR docking alignment and station-approach validation

DockSense is a dependency-free Python prototype that evaluates whether an AMR has reached a simulated docking station within configurable pose tolerances. It checks position and heading error, approach direction, settling stability and retry limits.

### What it does
- Computes planar position error and wrapped heading error.
- Checks station-specific position and yaw tolerances.
- Validates that the robot approaches from the configured approach corridor.
- Requires multiple consecutive stable samples before declaring a dock successful.
- Classifies failed attempts and applies a bounded retry policy.
- Emits a structured report with per-sample diagnostics.

### Run
Requires Python 3.11+; standard library only.

```bash
python docksense.py examples/successful_dock.json
python docksense.py examples/misaligned_dock.json
python -m unittest discover -s tests -v
```

### Coordinate and unit conventions
- Map-frame planar position: metres.
- Heading: radians.
- Positive heading: counter-clockwise.
- The station defines a target pose and an approach heading.
- Samples are synthetic and intended to demonstrate evaluation logic.

### Important limitations
- This is a pose-tolerance evaluator, not a motion planner, controller or safety function.
- It assumes the input pose estimate is already available and trustworthy.
- It does not account for robot footprint, pallet geometry, docking contacts, wheel slip, sensor covariance or dynamic obstacles.
- Thresholds must be established through robot geometry, localization performance and site commissioning.
- A successful software check does not authorize motion or prove a safe physical dock.

### Next engineering steps
1. Subscribe to a validated ROS 2 pose source and timestamp messages.
2. Add covariance-aware acceptance criteria and transform validation.
3. Include footprint-to-station clearance and contact/charger feedback.
4. Test approach trajectories in simulation before controlled site trials.

**Status:** offline prototype using synthetic pose samples; no live AMR or charging-station integration claimed.
