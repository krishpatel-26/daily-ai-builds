# Physical design assumptions

The sample AMR represents an illustrative robot with a 100 kg maximum payload and approximately 7 km/h speed reference. Neither value has been verified against an actual robot manual, motor controller or drive unit.

The prototype assumes a perfect horizontal plane and uses straight-line waypoint distances. It does not map aisles, perform SLAM, evaluate robot footprint or swept-path collisions, model drive-train load curves, or plan obstacle-free paths.

A real deployment requires verified motors, encoders, traction characteristics, battery protection, localization, safety scanners, emergency stop and site-specific protective measures.
