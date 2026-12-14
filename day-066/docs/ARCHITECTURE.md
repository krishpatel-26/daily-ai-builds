# Day 066 architecture

The application uses two isolated Python modules and a standard-library local HTTP server.

* **QueuePilot** receives immutable job inputs and schedules them using a non-preemptive heuristic. It tracks robot availability, machine availability, and prerequisite completion; it never sends commands to devices.
* **CitationGuard** receives plain text passages, an answer, and a question. It validates citation IDs, highlights risky retrieved text, and offers a basic lexical retrieval comparator.
* **API server** exposes /api/health, /api/demo and POST endpoints for scheduling, comparing, auditing, and retrieving.
* **Dashboard** is static HTML/CSS/JavaScript. It calls JSON APIs; no separate Node server is required.

No background tasks, persistent storage, third-party model, or cloud account is needed.
