# Boundaries and limitations

CycleTwin assumes serial machining and exchange, fixed durations, stable defect count, and one station's hypothetical elapsed time. It does not calculate coordinated multi-machine scheduling, motion planning, physical grip dynamics, or production-safe timing.

The handshake evaluates ordinary process-readiness bits only; machine safety must remain within a validated independent architecture. Never wire these example booleans to actuators.

ProofLedger audits **already structured** records and user-supplied references. It does not parse PDFs, detect visual tables, assess source-page truth, use OCR, infer semantic equivalence, or prove LLM factuality.

No authentication or persistent database is included; the HTTP server binds to localhost only. Do not use the app to govern equipment or certify business records.
