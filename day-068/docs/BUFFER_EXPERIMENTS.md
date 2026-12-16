# BufferSim experiment design

Start with 30 arrivals, one part every 24 seconds, upstream processing 18 seconds and downstream processing 30 seconds. Compare capacities 0, 1, 3, 5 and 10.

Track:
- total makespan/elapsed time,
- model throughput per hour,
- upstream blocked time,
- average part flow time,
- event sequence for individual parts.

Increasing buffer size need not improve throughput if the downstream machine is the bottleneck; it can instead affect upstream starvation, blocking, inventory and lead time. Repeat tests with differing arrival intervals and both processing durations.

No stochastic breakdowns, shift changes, automated conveyor motion or robot/cell safety handling are represented.
