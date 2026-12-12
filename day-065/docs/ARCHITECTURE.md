# Architecture

This is a Python-standard-library web application serving browser assets and JSON APIs. It binds to loopback only (127.0.0.1) for local use. The `app.py` router handles two GET routes and five POST routes.

CycleTwin's `cycletwin/engine.py` exposes `Station`, `evaluate`, `compare`, and `handshake`. All calculate deterministic outcomes and return JSON-serializable dictionaries.

ProofLedger's `proofledger/engine.py` exposes `audit` and `claim_verdict`. Inputs are already structured field/value pairs; no OCR, parsing, or document extraction is performed.

Client-side JavaScript loads `/api/demo` and posts scenario changes. There is no database, background worker, or machinery interface. The architecture intentionally distinguishes simulation output from deployment-qualified operational control.
