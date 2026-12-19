# ShiftFlow formulas

Production minutes = planned minutes - breaks minutes - downtime minutes.

Completed cycles = floor(production minutes × 60 / cycle seconds).

Modeled good parts = floor(completed cycles × specified yield fraction).

Rejected parts = completed cycles - good parts.

Modeled availability = production minutes / (planned minutes - breaks minutes), when the denominator is positive.

Ideal parts/hour = 3600 / cycle seconds.

A one-, two-, and three-shift comparison assumes independent shifts, identical duration and losses, and no downstream bottleneck. These formulas do not produce a complete OEE measurement because they lack independently recorded cycle counts, performance losses, and time-classification validation.
