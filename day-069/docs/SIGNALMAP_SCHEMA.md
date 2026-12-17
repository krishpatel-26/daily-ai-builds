# SignalMap I/O record schema

A signal entry contains:
- `name`: unique semantic identifier;
- `direction`: `PLC_TO_ROBOT`, `ROBOT_TO_PLC` or `INTERNAL`;
- `address`: nonempty symbolic or controller address;
- `description`: optional process description;
- `source`: original approved I/O sheet or diagram reference.

The auditor flags duplicate names, duplicate nonempty addresses, invalid directions, missing addresses, missing source references and missing names expected by the demonstration.

Actual controller addresses and wiring assignments must be obtained from approved engineering drawings; do not interpret demonstration entries as installed hardware mappings.
