# CycleTwin metrics and assumptions

Cycle time is modeled as `machining_s + exchange_s`; station elapsed time is `cycles * cycle_s + blocked_s`.

Good parts = cycles - defects. Good throughput = good parts * 3600 / elapsed time, in parts/h. Machining utilization = cycles * machining_s / elapsed time. Unproductive time = cycles * exchange_s + blocked_s.

For CNC-3, machining is 55s and exchange is 30s: baseline 85s/cycle. A target exchange of 20s gives 75s/cycle before accounting for unchanged blocked time and quality. These figures are hypothetical simulation inputs, not measured production optimization.

This model omits concurrency between stations, queue dynamics, fixture variation, stochastic stops, shift breaks, and machine-state ownership.
