# Failure modes requiring engineering review

VariantSafe: wrong switch selection, bracket incorrectly detected, sensor unavailable, ambiguous or low-confidence detection, part absent, unexpected part geometry, wrong robot path and calibration drift.

SignalMap: missing I/O reference, duplicate wiring address, wrong signal direction, stale process state, premature unclamp, unconfirmed robot clearance, inconsistent timestamps and malformed trace records.

The software detects only a subset of these conditions based on explicitly supplied data. Field wiring, PLC diagnostics, actual robot motion, hazards and safeguarding are outside its observability.
