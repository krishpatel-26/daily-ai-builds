# Dependency model

`dependencies(issue_id, depends_on)` stores prerequisite edges. Issue A depending on B cannot be marked Done while B is unfinished. New edges are checked for graph reachability to prevent cycles; self-dependencies are rejected.

## Verification

This describes the Day 059 SprintTrace prototype, unless marked as a proposed enhancement. See the automated tests and README for reproducible local checks.
