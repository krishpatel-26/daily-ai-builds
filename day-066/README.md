# Day 066/365 — QueuePilot + CitationGuard

Two functioning Python engineering prototypes with a localhost browser dashboard, JSON APIs, Windows launcher, synthetic examples, and automated tests.

**QueuePilot** is a deterministic multi-robot/machine dispatch heuristic with prerequisites, resource exclusion, priority/FIFO comparison, and makespan/utilization metrics.

**CitationGuard** identifies unknown source IDs, uncited answers, abstentions and simple instruction-injection patterns in untrusted retrieved text. It also provides a transparent lexical retrieval baseline.

## Start
Double-click `start_windows.bat` on Windows or execute `python app.py`. Open http://127.0.0.1:4266.

## Test
Execute `python -m unittest discover -s tests -v`. The original local project passed 24/24 unit tests and five HTTP smoke checks.

## Limits
The dispatch algorithm is not an optimal scheduling solver, not safety logic, and is not connected to machinery. Citation ID checking cannot prove the factual truth of an answer; attack detection is heuristic and incomplete. All demo records are synthetic.
