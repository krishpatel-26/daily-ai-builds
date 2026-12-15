# GripCheck calculation notes

Total mass = part mass + gripper mass + adapter mass + cabling allowance. Design payload limit = robot rated payload × user-selected working fraction. The rated payload utilization is total mass / rated payload × 100.

The illustrative center-of-mass offset magnitude is sqrt(x² + y² + z²). The static *gravity* moment in this simplified coordinate convention uses only horizontal offset sqrt(x²+y²): M = total mass × 9.81 × horizontal offset.

The scenario moment scales this simplified result by the user-provided positive factor named `assumed_accel_g`, but this factor is not a rigorous representation of combined robot acceleration or three-dimensional wrist dynamics.

Actual robot wrist loads require manufacturer-specific force/torque and inertia constraints, orientation, duty cycle, emergency stop dynamics and verified gripper geometry. A pass here is **not** an OEM-qualified payload approval.
