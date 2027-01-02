"""Offline directed-cycle detector for multi-AMR wait-for graphs."""
from __future__ import annotations

from typing import Any


def detect_deadlocks(robots: list[str], waits_for: list[dict[str, str]]) -> dict[str, Any]:
    if len(set(robots)) != len(robots):
        raise ValueError("Robot identifiers must be unique")
    if any(not robot for robot in robots):
        raise ValueError("Robot identifiers cannot be empty")

    known = set(robots)
    graph: dict[str, list[str]] = {robot: [] for robot in robots}

    for index, edge in enumerate(waits_for):
        if "robot" not in edge or "waits_for" not in edge:
            raise ValueError(f"Dependency {index} needs robot and waits_for")
        source, target = edge["robot"], edge["waits_for"]
        if source not in known or target not in known:
            raise ValueError(f"Dependency references unknown robot: {source} -> {target}")
        if source == target:
            raise ValueError(f"Self-dependency is invalid: {source}")
        if target not in graph[source]:
            graph[source].append(target)

    color = {robot: 0 for robot in robots}  # 0=unvisited, 1=active, 2=finished
    stack: list[str] = []
    cycles: list[list[str]] = []
    cycle_keys: set[tuple[str, ...]] = set()

    def visit(node: str) -> None:
        color[node] = 1
        stack.append(node)
        for neighbor in graph[node]:
            if color[neighbor] == 0:
                visit(neighbor)
            elif color[neighbor] == 1:
                start = stack.index(neighbor)
                cycle = stack[start:] + [neighbor]
                body = cycle[:-1]
                # Canonicalize rotation so the same directed cycle is reported once.
                rotations = [tuple(body[i:] + body[:i]) for i in range(len(body))]
                key = min(rotations)
                if key not in cycle_keys:
                    cycle_keys.add(key)
                    cycles.append(cycle)
        stack.pop()
        color[node] = 2

    for robot in robots:
        if color[robot] == 0:
            visit(robot)

    involved = sorted({robot for cycle in cycles for robot in cycle[:-1]})
    return {
        "status": "DEADLOCK_POTENTIAL" if cycles else "NO_CYCLE_DETECTED",
        "deadlock_cycles": cycles,
        "robots_in_cycles": involved,
        "wait_for_graph": graph,
        "edge_count": sum(len(neighbors) for neighbors in graph.values()),
    }


def main() -> None:
    import json
    import sys
    from pathlib import Path

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python deadlockwatch.py <scenario.json>")
    scenario = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    report = detect_deadlocks(scenario["robots"], scenario["waits_for"])
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
