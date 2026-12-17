# Automated regression plan

Run `python -m unittest discover -s tests -v`.

The bundled test file contains 24 unit tests:
- 12 variant checks: consistent EV and non-EV, mismatches, EV-only detection, sensor faults, missing part, unknown sensor, low confidence, auto-proposal, bad mode, bad policy and batch output.
- 12 I/O checks: complete map, missing required signal, duplicate name/address, invalid direction, missing provenance, empty trace, premature unclamp/start, timestamp ordering, malformed events and nonboolean states.

These are deliberately small synthetic tests. They do not establish detection accuracy, electrical compatibility, machine-safety performance, reliability statistics or suitability for deployment.
