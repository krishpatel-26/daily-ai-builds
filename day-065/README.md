# Day 065/365 — CycleTwin + ProofLedger

Two functioning Python standard-library engineering prototypes. CycleTwin simulates CNC and robot cycle throughput and normal-process readiness. ProofLedger reconciles structured evidence against expected reference records and validates exact claims.

## Start
On Windows, double-click `start_windows.bat` in this folder. Or run `python app.py` and open http://127.0.0.1:4265 .

## API
GET /api/health and /api/demo; POST /api/cycle, /api/compare, /api/handshake, /api/audit, /api/claim. All accept JSON where relevant.

## Example
For CNC-3: 55s machining + 30s exchange = 85s cycle baseline. A 20s exchange is a *hypothetical* comparison.

## Evidence limitations
Reconciliation requires user-supplied expected and extracted structured records. Matching values do not prove that the reference is correct. Citation verification is a literal source-ID/key/value match, not semantic factual verification.

## Industrial safety
No communications with machinery, no safety-rated logic, no live I/O. Do not use as an equipment controller or acceptance of industrial protective functions.

## Testing
Run `python -m unittest discover -s tests -v`. The original packaged project passed 24/24 unit tests and 7/7 HTTP checks locally. Additional repository docs provide usage examples and test scenarios.
