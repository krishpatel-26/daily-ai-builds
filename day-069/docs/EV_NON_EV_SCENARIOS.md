# EV / Non-EV scenario matrix

| Switch mode | Bracket sensed | Generic confidence | Cross-check outcome |
| --- | --- | --- | --- |
| EV | absent | high | Consistent |
| EV | present | high | Review required — mismatch |
| NON_EV | present | high | Consistent |
| NON_EV | absent | high | Review required — mismatch |
| Either | unknown | any | Review required |
| Either | any | low | Review required |
| Either | any | sensor unhealthy | Review required |

An EV-only guard intentionally does not compare both variants. This tradeoff must be evaluated from client requirements, failure modes, and approved controls before any real integration.
