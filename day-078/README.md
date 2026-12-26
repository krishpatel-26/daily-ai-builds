# Day 078 — FleetMind
## Multi-AGV dispatch, time-expanded path planning and traffic reservations

FleetMind is a deterministic, dependency-free prototype for coordinating a small fleet of autonomous mobile robots inside a warehouse or factory.

### What it does
- Loads a grid map with static obstacles, robot positions, battery state and delivery jobs.
- Assigns jobs using a battery-aware nearest-feasible-cost heuristic.
- Plans routes with time-expanded A* (space + time), including wait actions.
- Reserves cells and directed transitions so planned robots do not occupy the same cell at the same timestep or swap through the same corridor edge.
- Produces a dispatch plan with route, estimated travel steps, battery estimate and unassigned jobs.

### Run
Requires Python 3.11+; standard library only.

```bash
python fleetmind.py examples/warehouse.json
python -m unittest discover -s tests -v
```

### Model and assumptions
- Four-connected, uniform-cost grid; one action equals one discrete time step.
- Static obstacles only; no dynamic obstacle perception, localization uncertainty, wheel slip, acceleration profile, footprint geometry, turning radius or real robot kinematics.
- Each robot receives at most one job in this planning cycle.
- Battery use is a configurable linear estimate per grid step. It is not a battery-management model.
- Planning is prioritized and sequential: earlier routes reserve space before later routes are planned. This is a practical baseline, not globally optimal multi-agent path finding.
- A route is a planning suggestion only. It must not be sent directly to a real AGV/AMR without safety-rated sensing, localization validation, speed/zone limits, emergency-stop architecture, PLC interlocks, traffic-manager integration and commissioning.

### Architecture
`fleetmind.py` contains the grid model, time-expanded A* planner, reservation table and dispatch heuristic. The example map is synthetic. Tests cover obstacle avoidance, unreachable goals, reservation conflicts and dispatch feasibility.

### Next engineering steps
1. Replace the grid with a map imported from the site's SLAM/navigation stack.
2. Add robot footprints and swept-volume collision checks.
3. Add rolling-horizon replanning from live pose and obstacle updates.
4. Integrate ROS 2 Nav2 action interfaces and a PLC handshake through a supervised adapter.
5. Validate in Gazebo/Webots/Isaac Sim, then perform controlled site trials.

**Status:** local software simulation using synthetic data; no live fleet or factory hardware connection claimed.
