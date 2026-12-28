#!/usr/bin/env python3
"""Rule-based health checks for synthetic AMR sensor snapshots."""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Finding:
    name: str
    status: str
    message: str


def finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def check_freshness(name: str, sample: dict, now: float, max_age: float) -> Finding:
    stamp = sample.get("stamp")
    if not finite_number(stamp):
        return Finding(name, "FAIL", "timestamp is missing or not finite")
    age = now - stamp
    if age < -0.05:
        return Finding(name, "WARN", f"timestamp is {-age:.3f}s in the future")
    if age > max_age:
        return Finding(name, "FAIL", f"sample age {age:.3f}s exceeds {max_age:.3f}s")
    return Finding(name, "PASS", f"sample age {max(0.0, age):.3f}s")


def check_lidar(sample: dict, cfg: dict) -> Finding:
    ranges = sample.get("ranges", [])
    if not isinstance(ranges, list):
        return Finding("lidar_quality", "FAIL", "ranges must be a list")
    valid = [x for x in ranges if finite_number(x) and cfg["range_min"] <= x <= cfg["range_max"]]
    count = len(valid)
    ratio = count / len(ranges) if ranges else 0.0
    if count < cfg["min_valid_returns"]:
        return Finding("lidar_quality", "FAIL", f"only {count} valid returns; need {cfg['min_valid_returns']}")
    if ratio < cfg["min_valid_ratio"]:
        return Finding("lidar_quality", "WARN", f"valid-return ratio {ratio:.2f} is below {cfg['min_valid_ratio']:.2f}")
    return Finding("lidar_quality", "PASS", f"{count}/{len(ranges)} valid returns ({ratio:.2f})")


def check_imu(sample: dict, cfg: dict) -> Finding:
    accel = sample.get("accel", {})
    gyro = sample.get("gyro", {})
    keys = ("x", "y", "z")
    if not all(finite_number(v) for v in [accel.get(k) for k in keys] + [gyro.get(k) for k in keys]):
        return Finding("imu_plausibility", "FAIL", "IMU vector contains missing or non-finite values")
    a_norm = math.sqrt(sum(accel[k] ** 2 for k in keys))
    g_norm = math.sqrt(sum(gyro[k] ** 2 for k in keys))
    if a_norm > cfg["max_accel_norm"]:
        return Finding("imu_plausibility", "WARN", f"acceleration norm {a_norm:.2f} m/s² exceeds configured limit")
    if g_norm > cfg["max_gyro_norm"]:
        return Finding("imu_plausibility", "WARN", f"angular-rate norm {g_norm:.2f} rad/s exceeds configured limit")
    return Finding("imu_plausibility", "PASS", f"accel norm {a_norm:.2f} m/s²; gyro norm {g_norm:.2f} rad/s")


def check_odometry(samples: list, cfg: dict) -> Finding:
    if not isinstance(samples, list) or len(samples) < 2:
        return Finding("odometry_continuity", "WARN", "at least two odometry samples are needed")
    ordered = sorted(samples, key=lambda s: s.get("stamp", float("-inf")))
    for prev, cur in zip(ordered, ordered[1:]):
        if not finite_number(prev.get("stamp")) or not finite_number(cur.get("stamp")):
            return Finding("odometry_continuity", "FAIL", "odometry timestamp is invalid")
        dt = cur["stamp"] - prev["stamp"]
        if dt <= 0:
            return Finding("odometry_continuity", "FAIL", "odometry timestamps are not strictly increasing")
        p0, p1 = prev.get("position", {}), cur.get("position", {})
        if not all(finite_number(p.get(k)) for p in (p0, p1) for k in ("x", "y")):
            return Finding("odometry_continuity", "FAIL", "odometry position is missing or non-finite")
        distance = math.hypot(p1["x"] - p0["x"], p1["y"] - p0["y"])
        speed = distance / dt
        if speed > cfg["max_odom_speed"]:
            return Finding("odometry_continuity", "FAIL", f"implied speed {speed:.2f} m/s exceeds {cfg['max_odom_speed']:.2f} m/s")
    return Finding("odometry_continuity", "PASS", "timestamps and implied planar speed are plausible")


def evaluate(data: dict) -> dict:
    now = data.get("now")
    if not finite_number(now):
        raise ValueError("'now' must be a finite numeric timestamp")
    thresholds = data["thresholds"]
    sensors = data["sensors"]
    findings = [
        check_freshness("lidar_freshness", sensors.get("lidar", {}), now, thresholds["lidar_max_age"]),
        check_freshness("imu_freshness", sensors.get("imu", {}), now, thresholds["imu_max_age"]),
        check_freshness("odometry_freshness", sensors.get("odometry", {}), now, thresholds["odom_max_age"]),
        check_lidar(sensors.get("lidar", {}), thresholds),
        check_imu(sensors.get("imu", {}), thresholds),
        check_odometry(sensors.get("odometry", {}).get("history", []), thresholds),
    ]
    statuses = {f.status for f in findings}
    overall = "FAIL" if "FAIL" in statuses else "WARN" if "WARN" in statuses else "PASS"
    return {"overall": overall, "findings": [asdict(f) for f in findings],
            "ready_for_navigation_test": overall == "PASS",
            "note": "Diagnostic readiness only; never a safety authorization."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON telemetry snapshot")
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report["overall"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
