"""Simple local server health check: python scripts/health_check.py"""
import json
from urllib.request import urlopen

URL = "http://127.0.0.1:4265/api/health"
with urlopen(URL, timeout=5) as response:
    payload = json.load(response)
if payload.get("status") != "ok" or payload.get("simulation_only") is not True:
    raise SystemExit("Unexpected server health response")
print("Day 065 server healthy:", payload)
