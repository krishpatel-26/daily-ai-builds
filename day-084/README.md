# Day 084 — DeadlockWatch
## Multi-AMR wait-for graph and deadlock detection

DeadlockWatch is a dependency-free Python prototype that detects circular waiting conditions in a fleet of autonomous mobile robots. It models each robot as a node and each "waiting for" relationship as a directed edge. A directed cycle indicates a potential deadlock in the supplied snapshot.

### What it does
- Builds a directed wait-for graph from robot-to-robot dependencies.
- Detects directed cycles using depth-first search.
- Reports the robots participating in each detected cycle.
- Handles acyclic waits and isolated robots.
- Validates robot identifiers and rejects self-dependencies.
- Emits a structured diagnostic report for each snapshot.

### Run
Requires Python 3.11+; standard library only.

```bash
python deadlockwatch.py examples/clear_corridor.json
python deadlockwatch.py examples/deadlock_cycle.json
python -m unittest discover -s tests -v
```

### Input conventions
- Each edge `A waits_for B` means robot A cannot proceed until robot B releases a resource.
- The graph is a snapshot; edges must represent current, verified dependencies.
- Cycles indicate potential deadlock, not proof of physical collision or a complete fleet-level diagnosis.

### Engineering boundaries
- This is an offline graph-analysis prototype using synthetic dependencies.
- It does not connect to ROS 2, Nav2, FleetFlow, PLCs or physical robots.
- It does not select or execute a deadlock recovery action.
- Production systems need resource-level ownership, zone reservations, timestamps, stale-edge removal, starvation analysis and validated recovery policies.
- This is not a safety-rated function and does not replace protective devices or safety controls.

### Next steps
1. Derive wait-for edges from live zone reservation and fleet task state.
2. Add timestamped edge expiry and resource ownership.
3. Evaluate recovery candidates using task priority and safe retreat feasibility.
4. Validate multi-robot scenarios in simulation.

**Status:** offline wait-for graph deadlock detector; no live fleet integration claimed.
