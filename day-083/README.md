# Day 083 — FleetFlow
## Multi-AMR zone reservation and traffic coordination

FleetFlow is a dependency-free Python prototype for coordinating multiple autonomous mobile robots around shared, capacity-limited route zones. It grants time-bounded reservations, prevents conflicting occupancy, supports priority-aware queueing, expires stale leases and reports blocked requests.

### What it models
- Shared zones such as narrow aisles, intersections and transfer corridors.
- Capacity-limited reservations (capacity defaults to one).
- Time-bounded leases with explicit release and expiry.
- Contention reporting when a zone is already fully reserved.
- Duplicate-request protection and unknown-zone validation.
- Structured decisions for GRANTED, QUEUED, DENIED and EXPIRED outcomes.

### Run
Requires Python 3.11+; standard library only.

```bash
python fleetflow.py examples/normal_dispatch.json
python fleetflow.py examples/contention.json
python -m unittest discover -s tests -v
```

### Input conventions
- Time values: seconds on a monotonic simulation timeline.
- Priority: larger integer means higher priority.
- Each zone has a positive integer capacity.
- Reservations expire when the evaluation time reaches their lease expiry.
- Scenario data is synthetic and evaluated offline.

### Engineering boundaries
- This is a fleet-coordination logic prototype, not a production traffic manager.
- It does not connect to ROS 2 Nav2, a fleet manager, PLC or physical robot.
- It does not plan paths, prove collision freedom or provide a safety-rated function.
- Real deployments need map-based conflict zones, deadlock analysis, network partitions, clock discipline, recovery procedures and validated safety architecture.

### Next steps
1. Derive conflict zones from the facility map and planned paths.
2. Add deadlock detection and starvation monitoring.
3. Integrate with a fleet adapter and Nav2 task lifecycle.
4. Validate multi-robot scenarios in simulation before controlled site trials.

**Status:** offline reservation simulator using synthetic requests; no live fleet integration claimed.
