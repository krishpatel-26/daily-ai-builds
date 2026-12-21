# Route comparison and geometric scope

AMR MissionLab accepts a sequence of planar waypoints and calculates only the sum of direct Euclidean segments between successive points. This is not a collision-free path planner.

The endpoint POST /api/mission-compare evaluates the *same* ordered route at a set of candidate speeds. It reports estimated total duration, energy and screening flags for each speed.

Future route comparison should separately represent obstacles, forbidden regions, turn radii, motion limits and accessible corridors before using the word navigable.
