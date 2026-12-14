# Scheduling method

1. Reject duplicate job identifiers, invalid durations, invalid release times, unknown prerequisite IDs, invalid robot counts, and self-dependencies.
2. Store machine and robot availability times, initially zero.
3. Identify remaining jobs whose prerequisites have scheduled completion times.
4. Order eligible jobs by priority (higher first, then release time and ID) or by FIFO (release time then ID).
5. For the chosen job, select the robot with minimum earliest feasible start, resolving ties by robot index.
6. Reserve both robot and machine until completion. Repeat until all jobs are placed.
7. If no job is eligible while jobs remain, a cyclic dependency exists and the engine rejects the input.

The resulting method is a greedy list scheduler. It does not backtrack, solve mixed-integer programs, or guarantee optimal makespan.
