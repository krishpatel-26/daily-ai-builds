# Day 069/365 — VariantSafe + SignalMap

Two working Python research prototypes with a browser-based localhost dashboard.

## VariantSafe
An EV/non-EV program-variant simulation using hypothetical bracket-present sensor input, manual switch mode, basic sensor health and confidence checks. It supports EV-mode guarding, two-way cross-check and an **auto proposal** that never commands robot movement. Mismatches and unknown input require review.

## SignalMap
A process I/O mapping auditor. Detects duplicate signal names/addresses, missing addresses, missing source references, invalid directions and absent expected handshake signals. A separate event-trace auditor checks selected process sequencing prerequisites (grip confirmation before simulated unclamp request; robot clearance before simulated cycle start).

## Run
Double-click `start_windows.bat`, or execute `python app.py`, then open http://127.0.0.1:4269.

## Test
`python -m unittest discover -s tests -v`

## Boundaries
All data synthetic. No machine network interface, sensor driver, welding path control or safety-rated stopping logic. A real system must use certified risk-reduction measures and undergo on-site verification.
