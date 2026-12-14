# QueuePilot engineering overview

QueuePilot is an offline dispatcher for task sequences involving multiple robots and shared manufacturing resources. Every job has an ID, positive duration (abstract time units; seconds in the demo), machine name, release time, integer priority, and optional prerequisite IDs.

The engine assigns the next eligible job to the robot that can begin it earliest, respecting three constraints: robot not already busy, machine not already assigned, and prerequisite jobs complete. A final schedule includes a start and end timestamp and an assigned robot.

It is intentionally simple and auditable. It does **not** model actual motion, lockout, or safety functions and must never control CNC or robotic cells.
