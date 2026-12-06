# Day 059/365 — SprintTrace

A **Jira-inspired**, standalone engineering issue tracker and requirements-to-test traceability prototype. Not affiliated with or connected to Atlassian Jira.

## Features

- Kanban board with five workflow states, search, type filters, issue editor, assignees, priority and story points
- Persistent SQLite storage, REST API + Swagger docs
- Dependency DAG with cycle rejection; blocked tasks cannot be completed
- Evidence attached to tasks (test IDs, status, original reference), requirements coverage metric
- Append-only issue activity events, CSV export
- Explainable **rule-based** bug priority suggestions; this is **not** an AI model
- One-click demo seed of 10 **synthetic** EvidenceDock/GenNX-related tasks
- Responsive HTML/CSS/JavaScript UI; zero front-end npm dependencies

## Run on Windows

Extract ZIP, open `day-059-sprinttrace`, double-click `start_windows.bat`.
Or in Command Prompt:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.api:app --reload
```

Open http://127.0.0.1:8000. API docs at http://127.0.0.1:8000/docs.

## Run tests

```bat
python -m pytest -q
```

Tests create an isolated temporary SQLite database. Set `SPRINTTRACE_DB` to override location. Delete `sprinttrace.sqlite3` to reset the local demo.

## Important limitations

This is a **local demonstration**, not an enterprise issue tracker: no authentication, RBAC, migrations, remote collaboration, notification engine, external Jira integration or production security hardening. The evidence is user-entered; a `Pass` flag does **not** verify that any external test ran. Prioritization uses deterministic keyword matching, not AI. The activities table does not provide a cryptographically immutable audit trail.

© 2026 Prototype by Krish Patel · Daily AI Builds