# Day 069 API reference

Base URL: http://127.0.0.1:4269

GET /api/health — status and simulation-only indicator.
GET /api/demo — example observations, signal map, trace and analysis outputs.

POST /api/variant:
`{"observation":{"selected_mode":"EV","bracket_detected":true,"sensor_healthy":true,"part_present":true,"confidence":0.99},"policy":"cross_check"}`

POST /api/variant-batch:
`{"observations":[{"selected_mode":"EV","bracket_detected":false,"sensor_healthy":true,"part_present":true}],"policy":"cross_check"}`

POST /api/io-map:
`{"signals":[{"name":"cycle_done","direction":"PLC_TO_ROBOT","address":"DI001","source":"approved I/O row"}]}`

POST /api/trace:
`{"events":[{"time_s":0,"signal":"cycle_done","value":true}]}`

Local development only; JSON requests are capped at 500 KB. No authentication or production control interface is included.
