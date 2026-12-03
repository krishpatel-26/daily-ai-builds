# VoltFleet — EV Depot Charging Intelligence

**Day 056/365 · December 3, 2026**. A reproducible fleet charging research simulator that assigns EV charging power under a fixed 65 kW depot feeder limit, four connector capacity, departure deadlines, synthetic tariffs and charging efficiency.

## Algorithms
Three policies: round-robin, earliest-deadline-first, and tariff-aware urgency/slack heuristic. Metrics include vehicles ready by departure, unmet energy, electricity expense and a synthetic objective including unmet-energy penalties. The tariff-aware heuristic defers some low-urgency sessions when future prices are sufficiently lower; it is not mathematically optimal.

## Run
Python 3.11+, zero third-party packages.

```bash
python -m voltfleet.server
python -m unittest discover -s tests -v
```

Dashboard: http://127.0.0.1:4216 · Read-only API: `/api/report?seed=56`.

## Scientific limits
No real depot, load measurement, battery charge-curve taper, transformer thermal limit, demand charges, EV arrival process, utility tariff, or certified interconnection. No business cost savings established. Synthetic optimization experiments only.