# API specification

Base URL: http://127.0.0.1:4271

GET /api/health — returns status and simulation-only flag.
GET /api/demo — returns synthetic shift and sensor examples.

POST /api/shift — body matches Shift fields (label, planned_minutes, breaks_minutes, downtime_minutes, cycle_seconds, yield_fraction).
POST /api/shift-plan — {"shifts":[{...},{...}]}.
POST /api/shift-compare — {"shift":{...},"shift_counts":[1,2,3]}.
POST /api/savings — {"parts":360,"seconds_saved":10}.
POST /api/sensors — {"readings":[{"name":"A","detected":true,"healthy":true,"timestamp_s":99.8,"source":"demo"},...],"now_s":100,"max_age_s":2,"policy":"unanimous"}.
POST /api/sensor-batch — {"samples":[{"readings":[...],"now_s":100}]}.

This is an unauthenticated local demo server; do not deploy on public networks.
