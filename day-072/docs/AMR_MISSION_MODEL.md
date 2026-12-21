# AMR MissionLab calculation model

Distance is the sum of Euclidean line segments between consecutive planar waypoints.

Travel duration = distance / requested speed in metres per second.

Total mission duration = travel duration + dwell_seconds × (number of waypoints − 1).

Estimated energy = distance × energy_wh_per_m + total mission duration × idle_power_w / 3600.

Usable battery energy = nominal battery_wh × (1 − reserve_percent/100). Battery reserve passes if estimated energy is not greater than usable energy.

Payload passes if payload_kg <= max_payload_kg. Speed is flagged if greater than an illustrative 7 km/h (1.944444 m/s).

These simplistic formulas do not account for motor torque, battery SOC calibration, terrain, turning, acceleration, obstacle avoidance or localization reliability.
