# Evidence provenance

A supplied sensor source label may look like "Synthetic DI-101", a symbolic I/O reference, or a log-record locator. A nonempty string is necessary for a valid reading in this prototype.

The existence of a label does not prove the source actually contains that reading. SensorVote does not acquire PLC data, verify source hashes or check whether two logical sensors share a physical device.

Production evidence should include controller timestamps, logging sequence numbers, device IDs, wiring diagrams, health diagnostics, measurement calibration and immutable source records.
