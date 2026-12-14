# Conflict validation

A pair of scheduled jobs conflicts if their time intervals overlap **and** they share the same robot or machine. Intervals are half-open: [start, end), so a job ending at second 10 does not overlap a job starting at second 10.

The validator checks all unique pairs in a schedule, returns false on the first detected resource conflict, and true otherwise. This utility verifies resource exclusion only; it does not independently inspect prerequisite order. Unit tests cover both machine and robot constraints.

In the sample workflow, OUTFEED is a shared resource across two palletizing tasks, so the schedule cannot allocate the output location to two jobs simultaneously.
