# Day 080 — Nav2-PLC Bridge
## Supervisory handshake and fault-aware AMR mission state machine

A dependency-free Python prototype that models the supervisory interface between a ROS 2 Nav2 mission controller and an industrial PLC. It demonstrates explicit request/acknowledgement sequencing, permissive checks, timeout handling and fault latching without connecting to real hardware.

### What it models
- Mission request from the navigation side.
- PLC readiness and safety-permissive inputs.
- PLC acknowledgement and motion-enable handshake.
- Mission completion and controlled reset.
- Fault cases: missing acknowledgement, lost permissive, stale status and invalid transition.
- Event log with timestamped state changes and reasons.

### Run
Requires Python 3.11+; standard library only.

```bash
python bridge.py examples/normal_cycle.json
python bridge.py examples/permissive_drop.json
python -m unittest discover -s tests -v
```

### Design principle
The bridge is supervisory logic only. It does not implement a safety function, safety-rated stop, emergency-stop circuit, protective-field monitoring or certified PLC logic. Real installations must define the electrical interface, safety architecture, signal ownership, watchdogs, diagnostics, restart policy and risk assessment with the machine integrator.

### Example signal contract
Navigation -> PLC: `mission_request`, `mission_id`, `mission_complete`, `nav_fault`.
PLC -> Navigation: `plc_ready`, `permissive_ok`, `ack`, `motion_enable`, `plc_fault`.
All signals in this prototype are simulated booleans. A production interface needs an agreed protocol, heartbeat, sequence counter, timeout budget and deterministic fault response.

### Limitations and next steps
- Discrete-event simulation, not a ROS 2 node or PLC driver.
- No real-time guarantees, safety certification or physical I/O.
- Add ROS 2 lifecycle/action integration and an industrial protocol adapter only after the PLC signal list and safety concept are approved.
- Validate state transitions using hardware-in-the-loop testing and controlled commissioning.

**Status:** offline simulation with synthetic signal traces; no live PLC, Nav2 or AMR connection claimed.
