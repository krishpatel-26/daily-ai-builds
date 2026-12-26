import unittest

from fleetmind import Grid, Job, Reservations, Robot, TimeExpandedAStar, dispatch


class FleetMindTests(unittest.TestCase):
    def test_astar_routes_around_obstacle(self):
        grid = Grid(5, 3, {(2, 0), (2, 1), (2, 2)})
        # The wall spans the grid, so no route exists.
        path = TimeExpandedAStar(grid).plan((0, 1), (4, 1), Reservations())
        self.assertIsNone(path)

    def test_astar_finds_shortest_open_route(self):
        grid = Grid(5, 4, {(2, 1), (2, 2)})
        path = TimeExpandedAStar(grid).plan((0, 1), (4, 1), Reservations())
        self.assertIsNotNone(path)
        self.assertEqual(path[0], (0, 1))
        self.assertEqual(path[-1], (4, 1))
        self.assertEqual(len(path) - 1, 6)

    def test_vertex_reservation_forces_wait_or_detour(self):
        grid = Grid(3, 2)
        reservations = Reservations()
        reservations.vertices.add(((1, 0), 1))
        path = TimeExpandedAStar(grid).plan((0, 0), (2, 0), reservations)
        self.assertIsNotNone(path)
        self.assertNotEqual(path[1], (1, 0))

    def test_head_on_edge_swap_is_blocked(self):
        reservations = Reservations()
        reservations.edges.add(((1, 0), (0, 0), 1))
        self.assertFalse(reservations.available((0, 0), (1, 0), 1))

    def test_dispatch_respects_battery_reserve(self):
        grid = Grid(6, 2)
        robots = [Robot("R1", (0, 0), 20, reserve_pct=19, energy_per_step_pct=1.0)]
        jobs = [Job("FAR", (5, 0), priority=5)]
        result = dispatch(grid, robots, jobs)
        self.assertEqual(result["planned_robots"], 0)
        self.assertEqual(result["unassigned_jobs"], ["FAR"])

    def test_dispatch_assigns_unique_jobs(self):
        grid = Grid(8, 5, {(3, 1), (3, 2), (3, 3)})
        robots = [Robot("R1", (0, 0), 90), Robot("R2", (0, 4), 90)]
        jobs = [Job("J1", (7, 0), 3), Job("J2", (7, 4), 2)]
        result = dispatch(grid, robots, jobs)
        self.assertEqual(result["planned_robots"], 2)
        self.assertEqual(len({p["job"] for p in result["plans"]}), 2)


if __name__ == "__main__":
    unittest.main()
