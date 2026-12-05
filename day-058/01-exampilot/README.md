# ExamPilot — University Examination Operations Demo

Day 058/365 · UnifiedLane × academic operations. An executable, conflict-aware student exam planning system using synthetic records only. Built with Python 3.11+ standard library, with no external APIs or student data required.

## Features
- Seeded synthetic student registry with course registrations and attendance percentages.
- Configurable attendance threshold with a review queue; no automatic authoritative eligibility decisions.
- Greedy, constraint-checked timetable generation that avoids registered student exam overlap, room double booking, room capacity violations and faculty double booking.
- Four downloadable CSVs: date sheet, exam attendance registers, eligibility review queue and unscheduled course exceptions.
- Responsive web dashboard and JSON API.

## Run
```
python -m exampilot.server
python -m unittest discover -s tests -v
```
Open http://127.0.0.1:4220, JSON at `/api/report?count=420&minimum=0.75`.

## Important boundaries
Scheduling is a deterministic heuristic, not a proven optimal solver. No LLM required or used. It does not connect to the university UMS and does not upload or store student records. Actual eligibility rules, official timetable constraints and institutional access permissions must be confirmed before a pilot.

## Suggested demo
Change the cohort size, generate an exam schedule and export attendance registers. Then demonstrate how shortages and scheduling exceptions are flagged for human review. All data is fictional.
