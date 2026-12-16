# Interpreting line bottlenecks

At steady state, an isolated bottleneck stage with cycle duration T can process at most 3600/T parts per hour. For an ideal downstream 30-second stage, the upper bound is 120 parts/h, before maintenance, changeovers, availability and production losses.

Actual BufferSim output for finite batches also includes startup and end-of-batch effects. Do not equate model throughput with measured production OEE.

Investigate whether the upstream process is frequently blocked, whether the arrival process produces a growing queue, and whether extra intermediate buffer increases throughput or only work in process. A proper capacity decision should use observed inter-arrival and cycle-time distributions.
