# Verification and regression tests

Run `python -m unittest discover -s tests -v`.

The 28 tests in tests/test_engines.py exercise ShiftFlow calculations, three-shift comparison, duplicate shifts, invalid durations, excessive downtime, bad yield, scenario savings and SensorVote agreement, disagreement, staleness, unknown state, health, missing sources, future timestamps, majority/tie behavior, invalid sensor settings and batch evaluation.

These are code-level synthetic regression cases, not independently commissioned factory measurements or qualified sensor reliability performance.

Also run `python scripts/smoke.py` after starting the server to check the dashboard and core HTTP routes.
