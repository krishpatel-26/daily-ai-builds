# Database schema

Four SQLite tables: issues, dependencies, evidence, activity. Issue keys are derived as `SPT-{id:03d}`. Evidence and dependencies use foreign-key relationships. Activity records timestamps and descriptions of actions, but is not immutable.

## Verification

This describes the Day 059 SprintTrace prototype, unless marked as a proposed enhancement. See the automated tests and README for reproducible local checks.
