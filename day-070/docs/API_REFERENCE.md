# Day 070 HTTP API

Start the app and use base URL http://127.0.0.1:4270.

GET /api/health — status and hardware connection flag.
GET /api/demo — example calibration, metrology screen and alarm analysis.

POST /api/calibrate:
{"points":[{"pixel":[100,100],"world":[10,20]},...]}

POST /api/measure:
{"parameters":[0.1,0,0,0,0.1,10],"point_a":[100,100],"point_b":[300,100],"target_mm":20,"tolerance_mm":0.25}

POST /api/alarms:
{"events":[{"time_s":0,"code":"AIR_PRESSURE_LOW","source":"PLC log 001"}],"window_s":30}

Requests and responses use JSON. HTTP server is local-only and unauthenticated.
