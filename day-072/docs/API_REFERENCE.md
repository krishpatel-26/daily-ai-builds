# Day 072 API reference

Base: http://127.0.0.1:4272

GET /api/health — local status and hardware_connected=false.
GET /api/demo — example mission, speed comparisons, trace and I/O map.

POST /api/mission — Mission object containing mission_id, waypoints, payload_kg, speed_mps, battery_wh, reserve_percent, energy_wh_per_m, idle_power_w, dwell_seconds and max_payload_kg.

POST /api/mission-compare — {"mission":{...},"speeds":[0.5,1,1.5]}.
POST /api/trace — {"events":[{"time_s":0,"signal":"door_open","value":true}],"max_gap_s":10}.
POST /api/mapping — {"rows":[{"signal":"door_open","address":"DI001","source":"drawing row"}]}.

Requests are JSON and capped by declared Content-Length at 500 KB; the local server is not hardened for external access.
