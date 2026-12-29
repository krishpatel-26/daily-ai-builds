#!/usr/bin/env python3
"""Simulate a fault-aware supervisory handshake between Nav2 and a PLC."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class State(str, Enum):
    IDLE = "IDLE"
    REQUESTED = "REQUESTED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAULT = "FAULT"


@dataclass
class Snapshot:
    tick: int
    mission_request: bool = False
    mission_complete: bool = False
    nav_fault: bool = False
    plc_ready: bool = False
    permissive_ok: bool = False
    ack: bool = False
    motion_enable: bool = False
    plc_fault: bool = False
    heartbeat_ok: bool = True


@dataclass
class Bridge:
    ack_timeout: int = 3
    state: State = State.IDLE
    mission_id: str | None = None
    request_tick: int | None = None
    fault_reason: str | None = None
    events: list[dict[str, Any]] = field(default_factory=list)

    def transition(self, tick: int, new_state: State, reason: str) -> None:
        if self.state != new_state:
            self.events.append({"tick": tick, "from": self.state.value,
                                "to": new_state.value, "reason": reason})
            self.state = new_state

    def latch_fault(self, tick: int, reason: str) -> None:
        self.fault_reason = reason
        self.transition(tick, State.FAULT, reason)

    def step(self, s: Snapshot, mission_id: str = "mission-1") -> None:
        if self.state == State.FAULT:
            return
        if not s.heartbeat_ok:
            self.latch_fault(s.tick, "PLC heartbeat lost")
            return
        if s.nav_fault:
            self.latch_fault(s.tick, "navigation fault reported")
            return
        if s.plc_fault:
            self.latch_fault(s.tick, "PLC fault reported")
            return

        if self.state == State.IDLE:
            if s.mission_request:
                if not s.plc_ready or not s.permissive_ok:
                    self.latch_fault(s.tick, "mission requested without PLC readiness/permissive")
                    return
                self.mission_id = mission_id
                self.request_tick = s.tick
                self.transition(s.tick, State.REQUESTED, "mission request accepted")
            return

        if self.state == State.REQUESTED:
            if not s.permissive_ok:
                self.latch_fault(s.tick, "permissive lost while awaiting acknowledgement")
            elif s.ack:
                self.transition(s.tick, State.ACKNOWLEDGED, "PLC acknowledgement received")
            elif self.request_tick is not None and s.tick - self.request_tick > self.ack_timeout:
                self.latch_fault(s.tick, "PLC acknowledgement timeout")
            return

        if self.state == State.ACKNOWLEDGED:
            if not s.plc_ready or not s.permissive_ok:
                self.latch_fault(s.tick, "readiness/permissive lost before execution")
            elif s.motion_enable:
                self.transition(s.tick, State.EXECUTING, "PLC motion enable confirmed")
            return

        if self.state == State.EXECUTING:
            if not s.plc_ready or not s.permissive_ok or not s.motion_enable:
                self.latch_fault(s.tick, "execution permissive or motion enable lost")
            elif s.mission_complete:
                self.transition(s.tick, State.COMPLETED, "navigation reports mission complete")
            return

        if self.state == State.COMPLETED:
            if not s.mission_request:
                self.mission_id = None
                self.request_tick = None
                self.transition(s.tick, State.IDLE, "request cleared; bridge re-armed")

    def report(self) -> dict[str, Any]:
        return {"state": self.state.value, "mission_id": self.mission_id,
                "fault_reason": self.fault_reason, "events": self.events}


def run_scenario(data: dict[str, Any]) -> dict[str, Any]:
    cfg = data.get("config", {})
    bridge = Bridge(ack_timeout=int(cfg.get("ack_timeout", 3)))
    mission_id = str(data.get("mission_id", "mission-1"))
    for raw in data.get("trace", []):
        bridge.step(Snapshot(**raw), mission_id)
    return bridge.report()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    args = parser.parse_args()
    try:
        report = run_scenario(json.loads(args.scenario.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"scenario error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report["state"] == State.FAULT.value else 0


if __name__ == "__main__":
    raise SystemExit(main())
