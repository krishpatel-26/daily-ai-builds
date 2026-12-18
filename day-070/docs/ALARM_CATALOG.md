# Synthetic alarm catalog

| Alarm code | Severity (1–5) | Meaning |
|---|---:|---|
| DOOR_TIMEOUT | 3 | Door movement incomplete within configured time |
| GRIP_LOST | 5 | Part grip feedback missing/lost |
| SPINDLE_NOT_STOPPED | 5 | Spindle stopped feedback unavailable |
| AIR_PRESSURE_LOW | 4 | Low pneumatic pressure reported |
| PART_NOT_PRESENT | 3 | Part presence not confirmed |
| CYCLE_OVERRUN | 2 | Cycle exceeded expected time |
| SENSOR_DISAGREEMENT | 4 | Multiple process sensors disagree |

Severities are illustrative and not taken from a particular robot or CNC manufacturer. An unknown code is assigned category 'unknown' and minimal severity, with an explicit review warning.

Alarm severity prioritization is not an automatic industrial safety response.
