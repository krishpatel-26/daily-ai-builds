# JSON API reference

Base URL: http://127.0.0.1:4266

GET /api/health — status and day number.
GET /api/demo — synthetic jobs, baseline scheduling results, and citation audit.

POST /api/schedule — body {"jobs":[{"id":"A","duration":5,"machine":"CNC-3","requires":[]}],"robots":2,"policy":"priority"}.
POST /api/compare — body {"jobs":[...],"robots":2}; returns both priority and FIFO schedules.
POST /api/audit — body {"question":"...","answer":"... [S1]","passages":[{"id":"S1","text":"..."}]}.
POST /api/retrieve — body {"query":"X travel","passages":[{"id":"S1","text":"X travel 500 mm"}],"top_k":5}.

No authentication or persistence; only run locally with nonsensitive demo data.
