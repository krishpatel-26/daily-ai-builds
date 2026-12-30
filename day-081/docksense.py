#!/usr/bin/env python3
"""Evaluate synthetic AMR docking pose samples against station tolerances."""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


def wrap_angle(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


@dataclass
class SampleResult:
    index: int
    position_error_m: float
    heading_error_deg: float
    approach_error_deg: float
    within_pose_tolerance: bool
    stable: bool
    reason: str


def evaluate(data: dict[str, Any]) -> dict[str, Any]:
    station = data["station"]
    cfg = data["config"]
    samples = data["samples"]
    target = station["target_pose"]
    approach_heading = float(station["approach_heading_rad"])
    pos_tol = float(cfg["position_tolerance_m"])
    yaw_tol = math.radians(float(cfg["heading_tolerance_deg"]))
    approach_tol = math.radians(float(cfg["approach_tolerance_deg"]))
    stable_required = int(cfg["stable_samples_required"])
    max_retries = int(cfg["max_retries"])

    if pos_tol <= 0 or yaw_tol <= 0 or approach_tol <= 0:
        raise ValueError("pose and approach tolerances must be positive")
    if stable_required < 1 or max_retries < 0:
        raise ValueError("stable_samples_required must be >= 1 and max_retries >= 0")
    if not isinstance(samples, list) or not samples:
        raise ValueError("samples must be a non-empty list")

    results: list[SampleResult] = []
    stable_run = 0
    successful = False
    attempts = 1
    previous_stamp: float | None = None

    for i, sample in enumerate(samples):
        stamp = float(sample["stamp"])
        if previous_stamp is not None and stamp <= previous_stamp:
            raise ValueError("sample timestamps must be strictly increasing")
        previous_stamp = stamp
        pose = sample["pose"]
        dx = float(pose["x"]) - float(target["x"])
        dy = float(pose["y"]) - float(target["y"])
        position_error = math.hypot(dx, dy)
        heading_error = abs(wrap_angle(float(pose["yaw"]) - float(target["yaw"])))
        approach_error = abs(wrap_angle(float(pose["yaw"]) - approach_heading))
        pose_ok = position_error <= pos_tol and heading_error <= yaw_tol
        approach_ok = approach_error <= approach_tol
        motion_speed = abs(float(sample.get("linear_speed_mps", 0.0)))
        yaw_rate = abs(float(sample.get("yaw_rate_radps", 0.0)))
        stable = pose_ok and approach_ok and motion_speed <= float(cfg["max_settling_speed_mps"]) and yaw_rate <= float(cfg["max_settling_yaw_rate_radps"])

        if stable:
            stable_run += 1
        else:
            stable_run = 0

        if position_error > pos_tol:
            reason = "position outside tolerance"
        elif heading_error > yaw_tol:
            reason = "heading outside tolerance"
        elif not approach_ok:
            reason = "approach heading outside tolerance"
        elif motion_speed > float(cfg["max_settling_speed_mps"]):
            reason = "linear speed above settling limit"
        elif yaw_rate > float(cfg["max_settling_yaw_rate_radps"]):
            reason = "yaw rate above settling limit"
        else:
            reason = "stable pose sample"

        results.append(SampleResult(i, round(position_error, 4),
                                    round(math.degrees(heading_error), 3),
                                    round(math.degrees(approach_error), 3),
                                    pose_ok and approach_ok, stable, reason))
        if stable_run >= stable_required:
            successful = True
            break

        if sample.get("retry_boundary", False):
            attempts += 1
            stable_run = 0
            if attempts > max_retries + 1:
                break

    return {
        "station_id": station.get("station_id", "station-unknown"),
        "status": "DOCKED" if successful else "NOT_DOCKED",
        "attempts": min(attempts, max_retries + 1),
        "stable_samples_required": stable_required,
        "samples_evaluated": len(results),
        "diagnostics": [asdict(r) for r in results],
        "note": "Pose-tolerance result only; not a motion or safety authorization."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.scenario.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"scenario error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "DOCKED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
