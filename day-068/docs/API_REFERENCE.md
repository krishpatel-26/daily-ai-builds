# Day 068 JSON API

Start the application with `python app.py` and use http://127.0.0.1:4268.

GET /api/health — uptime-ready status and simulation-only flag.
GET /api/demo — synthetic inputs and deterministic outputs for both builds.

POST /api/simulate — {"arrivals":30,"arrival_interval_s":24,"upstream_cycle_s":18,"downstream_cycle_s":30,"buffer_capacity":3,"warmup_s":0}
POST /api/compare — {"line":{...},"capacities":[0,1,3,5]}
POST /api/convert — {"value":"500","from_unit":"mm","to_unit":"m"}
POST /api/reconcile — {"expected":[{"key":"x","value":"500","unit":"mm"}],"actual":[{"key":"x","value":"50","unit":"cm","source":"p4"}]}

The application is localhost-only, unauthenticated, and intended for controlled demonstration data.
