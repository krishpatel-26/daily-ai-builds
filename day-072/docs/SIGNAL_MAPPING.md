# Signal mapping audit

Each map row has three supported fields: signal, address and source.

InterlockProof flags missing semantic signal name, empty I/O address, missing reference label, duplicate signal name and duplicate address.

A unique address and nonempty reference string do not prove the wiring is correct. In a real plant, addresses must be checked against approved electrical drawings, controller assignment, active-low/high polarity, signal ownership, handshake timing and fieldbus configuration.
