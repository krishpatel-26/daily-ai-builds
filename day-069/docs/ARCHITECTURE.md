# Day 069 architecture

This project contains two Python-standard-library engines, a localhost JSON HTTP service, and a static HTML/CSS/JS interface.

VariantSafe accepts structured hypothetical sensor and mode observations, evaluates policies and outputs review/consistency decisions. SignalMap checks a user-defined normal-process I/O mapping and event trace for selected sequencing rules.

No direct connection to a camera, PLC, robot controller, welding equipment, conveyor, or safety circuit exists. The HTTP service binds to 127.0.0.1.
