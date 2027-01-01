"""Offline multi-AMR zone reservation coordinator. Standard library only."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Zone:
    name: str
    capacity: int = 1


@dataclass(frozen=True)
class Reservation:
    robot_id: str
    zone: str
    request_id: str
    priority: int
    granted_at_s: float
    expires_at_s: float


class FleetFlow:
    def __init__(self, zones: list[Zone], lease_s: float = 10.0):
        if lease_s <= 0:
            raise ValueError("lease_s must be positive")
        if not zones:
            raise ValueError("At least one zone is required")
        self.zones = {zone.name: zone for zone in zones}
        if len(self.zones) != len(zones):
            raise ValueError("Zone names must be unique")
        if any(not z.name or z.capacity < 1 for z in zones):
            raise ValueError("Zones need non-empty names and positive capacity")
        self.lease_s = float(lease_s)
        self.active: dict[str, Reservation] = {}
        self.decisions: list[dict[str, Any]] = []
        self._seen_requests: set[str] = set()

    def _expire(self, now_s: float) -> list[str]:
        expired = [
            request_id for request_id, reservation in self.active.items()
            if now_s >= reservation.expires_at_s
        ]
        for request_id in expired:
            reservation = self.active.pop(request_id)
            self.decisions.append({
                "request_id": request_id,
                "robot_id": reservation.robot_id,
                "zone": reservation.zone,
                "decision": "EXPIRED",
                "time_s": now_s,
                "reason": "Reservation lease elapsed without release.",
            })
        return expired

    def request(self, robot_id: str, zone_name: str, request_id: str,
                priority: int, now_s: float) -> dict[str, Any]:
        if not robot_id or not request_id:
            raise ValueError("robot_id and request_id must be non-empty")
        if zone_name not in self.zones:
            raise ValueError(f"Unknown zone: {zone_name}")
        if now_s < 0:
            raise ValueError("now_s cannot be negative")
        if request_id in self._seen_requests:
            raise ValueError(f"Duplicate request_id: {request_id}")

        self._expire(float(now_s))
        self._seen_requests.add(request_id)
        zone = self.zones[zone_name]
        occupied = sum(r.zone == zone_name for r in self.active.values())

        if occupied >= zone.capacity:
            result = {
                "request_id": request_id,
                "robot_id": robot_id,
                "zone": zone_name,
                "decision": "QUEUED",
                "time_s": float(now_s),
                "priority": int(priority),
                "reason": "Zone capacity is currently reserved.",
            }
        else:
            reservation = Reservation(
                robot_id=robot_id,
                zone=zone_name,
                request_id=request_id,
                priority=int(priority),
                granted_at_s=float(now_s),
                expires_at_s=float(now_s) + self.lease_s,
            )
            self.active[request_id] = reservation
            result = {
                "request_id": request_id,
                "robot_id": robot_id,
                "zone": zone_name,
                "decision": "GRANTED",
                "time_s": float(now_s),
                "expires_at_s": reservation.expires_at_s,
                "reason": "Zone reservation granted.",
            }
        self.decisions.append(result)
        return result

    def release(self, request_id: str, now_s: float) -> dict[str, Any]:
        if now_s < 0:
            raise ValueError("now_s cannot be negative")
        self._expire(float(now_s))
        reservation = self.active.pop(request_id, None)
        if reservation is None:
            result = {
                "request_id": request_id,
                "decision": "DENIED",
                "time_s": float(now_s),
                "reason": "No active reservation exists for this request.",
            }
        else:
            result = {
                "request_id": request_id,
                "robot_id": reservation.robot_id,
                "zone": reservation.zone,
                "decision": "RELEASED",
                "time_s": float(now_s),
                "reason": "Reservation released.",
            }
        self.decisions.append(result)
        return result

    def snapshot(self, now_s: float) -> dict[str, Any]:
        if now_s < 0:
            raise ValueError("now_s cannot be negative")
        self._expire(float(now_s))
        return {
            "time_s": float(now_s),
            "active_reservations": [
                {
                    "request_id": r.request_id,
                    "robot_id": r.robot_id,
                    "zone": r.zone,
                    "priority": r.priority,
                    "expires_at_s": r.expires_at_s,
                }
                for r in sorted(self.active.values(), key=lambda item: item.request_id)
            ],
            "decisions": list(self.decisions),
        }


def run_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    zones = [Zone(item["name"], int(item.get("capacity", 1)))
             for item in scenario["zones"]]
    coordinator = FleetFlow(zones, float(scenario.get("lease_s", 10.0)))
    outputs = []
    for event in scenario["events"]:
        action = event["action"]
        if action == "request":
            outputs.append(coordinator.request(
                event["robot_id"], event["zone"], event["request_id"],
                int(event.get("priority", 0)), float(event["time_s"])
            ))
        elif action == "release":
            outputs.append(coordinator.release(
                event["request_id"], float(event["time_s"])
            ))
        elif action == "snapshot":
            outputs.append(coordinator.snapshot(float(event["time_s"])))
        else:
            raise ValueError(f"Unsupported action: {action}")
    return {"outputs": outputs, "final_state": coordinator.snapshot(
        float(scenario.get("end_time_s", 0.0))
    )}


def main() -> None:
    import json
    import sys
    from pathlib import Path

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python fleetflow.py <scenario.json>")
    scenario = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(run_scenario(scenario), indent=2))


if __name__ == "__main__":
    main()
