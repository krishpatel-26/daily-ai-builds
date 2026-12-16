# Day 068/365 — BufferSim + UnitGuard

Two runnable engineering research prototypes, implemented with Python standard-library code and a browser dashboard.

**BufferSim** models a simplified two-stage production flow with finite work-in-process buffering. It reports completed parts, total elapsed time, estimated throughput, upstream blocking, average flow time, and per-part events. Compare different buffer capacities.

**UnitGuard** converts engineering quantities across explicitly supported dimensions using Python Decimal and audits supplied structured reference/extracted fields. It flags incompatible units, duplicate keys, out-of-tolerance numbers, missing references and unexpected fields.

## Run
On Windows double-click `start_windows.bat` or run `python app.py` and visit http://127.0.0.1:4268.

## Test
Run `python -m unittest discover -s tests -v`.

## HTTP API
GET /api/health and /api/demo. POST /api/simulate, /api/compare, /api/convert, /api/reconcile.

## Important
Both engines use synthetic inputs and deterministic rules, not trained ML models. BufferSim does not connect to industrial machinery; UnitGuard does not extract PDF files or validate source-document truth. Engineering acceptance requires separately validated models and references.
