"""FleetMind: small deterministic multi-AGV dispatch and traffic planner.

This is a simulation/decision-support prototype, not a safety controller.
"""
from __future__ import annotations

import heapq
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

Cell = tuple[int, int]


@dataclass(frozen=True)
class Robot:
    name: str
    start: Cell
    battery_pct: float
    reserve_pct: float = 15.0
    energy_per_step_pct: float = 0.35


@dataclass(frozen=True)
class Job:
    name: str
    goal: Cell
    priority: int = 1


class Grid:
    def __init__(self, width: int, height: int, obstacles: Iterable[Cell] = ()):
        if width <= 0 or height <= 0:
            raise ValueError("Grid dimensions must be positive")
        self.width, self.height = width, height
        self.obstacles = set(obstacles)
        if any(not self.inside(p) for p in self.obstacles):
            raise ValueError("Obstacle lies outside the grid")

    def inside(self, p: Cell) -> bool:
        return 0 <= p[0] < self.width and 0 <= p[1] < self.height

    def free(self, p: Cell) -> bool:
        return self.inside(p) and p not in self.obstacles

    def neighbors(self, p: Cell) -> list[Cell]:
        x, y = p
        candidates = [(x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)]
        return [q for q in candidates if self.free(q)]


class Reservations:
    """Vertex and edge reservations indexed by discrete timestep."""
    def __init__(self):
        self.vertices: set[tuple[Cell, int]] = set()
        self.edges: set[tuple[Cell, Cell, int]] = set()

    def available(self, source: Cell, target: Cell, arrival_t: int) -> bool:
        if (target, arrival_t) in self.vertices:
            return False
        # Prevent head-on swaps on the same edge during one timestep.
        if (target, source, arrival_t) in self.edges:
            return False
        return True

    def reserve_cell(self, cell: Cell, start_t: int, end_t: int) -> None:
        for t in range(start_t, end_t + 1):
            self.vertices.add((cell, t))

    def release_cell(self, cell: Cell) -> None:
        self.vertices = {(p, t) for p, t in self.vertices if p != cell}

    def reserve(self, path: list[Cell], hold_until: int = 0) -> None:
        for t, cell in enumerate(path):
            self.vertices.add((cell, t))
            if t:
                self.edges.add((path[t - 1], cell, t))
        # A completed robot remains parked at its goal for the planning horizon.
        if path:
            self.reserve_cell(path[-1], len(path), hold_until)


class TimeExpandedAStar:
    MOVES = ((0, -1), (1, 0), (0, 1), (-1, 0), (0, 0))

    def __init__(self, grid: Grid, max_time: int = 160):
        self.grid = grid
        self.max_time = max_time

    @staticmethod
    def heuristic(a: Cell, b: Cell) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def plan(self, start: Cell, goal: Cell, reservations: Reservations) -> list[Cell] | None:
        if not self.grid.free(start) or not self.grid.free(goal):
            return None
        if start == goal:
            return [start]

        # State includes time because the same cell can be valid at different times.
        start_state = (start[0], start[1], 0)
        frontier: list[tuple[int, int, tuple[int, int, int]]] = []
        heapq.heappush(frontier, (self.heuristic(start, goal), 0, start_state))
        parent: dict[tuple[int, int, int], tuple[int, int, int] | None] = {start_state: None}
        best_g = {start_state: 0}
        final_state = None

        while frontier:
            _, g, state = heapq.heappop(frontier)
            if g != best_g.get(state):
                continue
            x, y, t = state
            cell = (x, y)
            if cell == goal:
                final_state = state
                break
            if t >= self.max_time:
                continue

            for dx, dy in self.MOVES:
                nxt = (x + dx, y + dy)
                nt = t + 1
                if not self.grid.free(nxt) or not reservations.available(cell, nxt, nt):
                    continue
                ns = (nxt[0], nxt[1], nt)
                ng = g + 1
                if ng < best_g.get(ns, 10**12):
                    best_g[ns] = ng
                    parent[ns] = state
                    priority = ng + self.heuristic(nxt, goal)
                    heapq.heappush(frontier, (priority, ng, ns))

        if final_state is None:
            return None
        states = []
        cursor = final_state
        while cursor is not None:
            states.append((cursor[0], cursor[1]))
            cursor = parent[cursor]
        return list(reversed(states))


def dispatch(grid: Grid, robots: list[Robot], jobs: list[Job], max_time: int = 160) -> dict:
    """Assign one job per robot using priority, then feasible route cost."""
    planner = TimeExpandedAStar(grid, max_time=max_time)
    reservations = Reservations()
    pending = sorted(jobs, key=lambda j: (-j.priority, j.name))
    plans = []
    used_jobs: set[str] = set()

    # Stable ordering makes results reproducible; low battery robots are considered first.
    ordered_robots = sorted(robots, key=lambda r: (r.battery_pct - r.reserve_pct, r.name))
    # Unplanned robots are treated as stationary obstacles at their initial poses.
    for robot in ordered_robots:
        reservations.reserve_cell(robot.start, 0, planner.max_time)
    for robot in ordered_robots:
        reservations.release_cell(robot.start)
        candidates = []
        for job in pending:
            if job.name in used_jobs:
                continue
            path = planner.plan(robot.start, job.goal, reservations)
            if path is None:
                continue
            energy = max(0, len(path) - 1) * robot.energy_per_step_pct
            remaining = robot.battery_pct - energy
            if remaining < robot.reserve_pct:
                continue
            # Higher priority dominates, then shortest path and lower energy.
            score = (-job.priority, len(path), energy, job.name)
            candidates.append((score, job, path, remaining))
        if not candidates:
            continue
        _, job, path, remaining = min(candidates, key=lambda item: item[0])
        reservations.reserve(path, hold_until=planner.max_time)
        used_jobs.add(job.name)
        plans.append({
            "robot": robot.name,
            "job": job.name,
            "priority": job.priority,
            "path": path,
            "steps": len(path) - 1,
            "estimated_battery_remaining_pct": round(remaining, 2),
        })

    return {
        "plans": plans,
        "unassigned_jobs": [j.name for j in pending if j.name not in used_jobs],
        "planned_robots": len(plans),
        "total_steps": sum(p["steps"] for p in plans),
    }


def load_config(path: str) -> tuple[Grid, list[Robot], list[Job]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    grid_data = data["grid"]
    grid = Grid(grid_data["width"], grid_data["height"], map(tuple, grid_data.get("obstacles", [])))
    robots = [
        Robot(
            name=r["name"], start=tuple(r["start"]), battery_pct=float(r["battery_pct"]),
            reserve_pct=float(r.get("reserve_pct", 15)),
            energy_per_step_pct=float(r.get("energy_per_step_pct", 0.35)),
        )
        for r in data["robots"]
    ]
    jobs = [Job(name=j["name"], goal=tuple(j["goal"]), priority=int(j.get("priority", 1))) for j in data["jobs"]]
    if len({r.name for r in robots}) != len(robots) or len({j.name for j in jobs}) != len(jobs):
        raise ValueError("Robot and job names must be unique")
    if any(not grid.free(r.start) for r in robots):
        raise ValueError("Every robot must start on a free cell")
    return grid, robots, jobs


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python fleetmind.py examples/warehouse.json")
    grid, robots, jobs = load_config(sys.argv[1])
    result = dispatch(grid, robots, jobs)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
