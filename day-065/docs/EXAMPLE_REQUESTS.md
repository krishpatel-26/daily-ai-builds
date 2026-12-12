# Example API requests

From the local project folder, start `python app.py`. In another shell:

```bash
curl http://127.0.0.1:4265/api/health
curl http://127.0.0.1:4265/api/demo
curl -X POST http://127.0.0.1:4265/api/cycle -H "Content-Type: application/json" -d '{"name":"CNC-3","machining_s":55,"exchange_s":30,"cycles":100,"defects":2,"blocked_s":150}'
curl -X POST http://127.0.0.1:4265/api/handshake -H "Content-Type: application/json" -d '{"cycle_done":true,"spindle_stopped":true,"tool_clear":true,"exchange_position":true,"door_open":false,"outfeed_available":true,"robot_link_fresh":true}'
```

Windows Command Prompt quoting differs from Bash; using the browser dashboard is easier for interactive tests.
