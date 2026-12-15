# Day 067 API

Base: http://127.0.0.1:4267

GET /api/health — minimal status and research-only flag.
GET /api/demo — two synthetic example inputs and evaluated results.

POST /api/grip — body matching Payload fields; returns mass/margin/moment screen.
POST /api/sweep — body {"payload":{...},"part_masses":[1.0,2.0,3.0]}.
POST /api/diff — body {"old":[{"key":"...","value":"...","source":"..."}],"new":[...]}.
POST /api/delta — body {"old_value":"10","new_value":"12"}.
POST /api/citations — body {"rows":[{"key":"x","value":"500","source":"p4"}]}.

The prototype accepts JSON, handles common invalid payloads with 400 responses, and has no authentication, rate limiting, or persistence.
