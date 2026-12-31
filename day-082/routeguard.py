"""Offline AMR route-health monitor. Python standard library only."""
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RouteGuardConfig:
    max_cross_track_m: float = 0.45
    progress_epsilon_m: float = 0.08
    stuck_timeout_s: float = 8.0
    heartbeat_timeout_s: float = 2.0
    completion_tolerance_m: float = 0.12
    max_recovery_attempts: int = 2


class RouteGuard:
    VALID_NAV2_STATES = {"ACTIVE", "SUCCEEDED", "FAILED"}

    def __init__(self, config: RouteGuardConfig | None = None):
        self.config = config or RouteGuardConfig()

    def evaluate(self, samples: list[dict[str, Any]], recovery_attempts: int = 0) -> dict[str, Any]:
        if not samples:
            raise ValueError("At least one telemetry sample is required")
        if recovery_attempts < 0:
            raise ValueError("recovery_attempts cannot be negative")

        previous_t = None
        best_remaining = float("inf")
        last_progress_t = float(samples[0]["t_s"])
        diagnostics = []
        final_state = "MONITORING"
        reason = "Route telemetry is within configured limits."

        for index, sample in enumerate(samples):
            required = {"t_s", "remaining_m", "cross_track_m", "heartbeat_age_s", "nav2_status"}
            missing = required - sample.keys()
            if missing:
                raise ValueError(f"Sample {index} missing fields: {sorted(missing)}")

            t = float(sample["t_s"])
            remaining = float(sample["remaining_m"])
            cross_track = abs(float(sample["cross_track_m"]))
            heartbeat_age = float(sample["heartbeat_age_s"])
            nav2 = str(sample["nav2_status"]).upper()

            if previous_t is not None and t <= previous_t:
                raise ValueError("Telemetry timestamps must be strictly increasing")
            if min(t, remaining, cross_track, heartbeat_age) < 0:
                raise ValueError("Telemetry values cannot be negative")
            if nav2 not in self.VALID_NAV2_STATES:
                raise ValueError(f"Unsupported Nav2 status: {nav2}")
            previous_t = t

            if remaining < best_remaining - self.config.progress_epsilon_m:
                best_remaining = remaining
                last_progress_t = t

            sample_state = "HEALTHY"
            sample_reason = "Progress and telemetry are within limits."

            if heartbeat_age > self.config.heartbeat_timeout_s:
                sample_state = "ABORT_REQUIRED"
                sample_reason = "Heartbeat is stale; supervisory visibility is lost."
            elif nav2 == "FAILED":
                sample_state = "ABORT_REQUIRED"
                sample_reason = "Nav2 reported a terminal failure."
            elif cross_track > self.config.max_cross_track_m:
                sample_state = "RECOVERY_REQUIRED"
                sample_reason = "Cross-track deviation exceeds the configured limit."
            elif t - last_progress_t >= self.config.stuck_timeout_s and remaining > self.config.completion_tolerance_m:
                sample_state = "RECOVERY_REQUIRED"
                sample_reason = "Route progress has stalled beyond the configured timeout."
            elif nav2 == "SUCCEEDED" and remaining <= self.config.completion_tolerance_m:
                sample_state = "COMPLETED"
                sample_reason = "Nav2 succeeded and remaining distance is within tolerance."

            diagnostics.append({
                "t_s": t,
                "remaining_m": remaining,
                "cross_track_m": cross_track,
                "state": sample_state,
                "reason": sample_reason,
            })

            if sample_state == "ABORT_REQUIRED":
                final_state, reason = "ABORTED", sample_reason
                break
            if sample_state == "RECOVERY_REQUIRED":
                if recovery_attempts < self.config.max_recovery_attempts:
                    final_state, reason = "RECOVERY_REQUIRED", sample_reason
                else:
                    final_state, reason = "ABORTED", "Recovery-attempt limit reached. " + sample_reason
                break
            if sample_state == "COMPLETED":
                final_state, reason = "COMPLETED", sample_reason
                break

        return {
            "state": final_state,
            "reason": reason,
            "recovery_attempts": recovery_attempts,
            "diagnostics": diagnostics,
        }


def main() -> None:
    import json
    import sys
    from pathlib import Path

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python routeguard.py <scenario.json>")
    scenario = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    config = RouteGuardConfig(**scenario.get("config", {}))
    report = RouteGuard(config).evaluate(
        scenario["samples"], scenario.get("recovery_attempts", 0)
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
