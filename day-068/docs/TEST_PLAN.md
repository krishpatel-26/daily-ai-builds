# Test plan

Run `python -m unittest discover -s tests -v`.

BufferSim regression cases check completed count, empty input, per-part event count, monotonic completion, arrival/completion ordering, zero buffer capacity, nonnegative blockage, nonzero throughput, invalid negative capacity, invalid cycle time, capacity comparison count, single-part behavior and warmup handling.

UnitGuard regression cases cover mm/metre, cm/mm, bar/MPa, grams/kg, incompatible dimensions, unknown units, invalid numbers, mixed-unit matching, out-of-tolerance values, missing fields, duplicate keys, missing source IDs, negative tolerance and incompatible values.

Tests validate these local computations and examples; there is no independent industrial benchmark or real PDF extraction validation.
