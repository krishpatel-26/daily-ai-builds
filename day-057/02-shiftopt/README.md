# ShiftOpt — Factory Scheduling and Energy Trade-off Lab

Day 057/365. A reproducible single-machine manufacturing scheduler with 14 orders, energy tariffs, deadlines, priorities, and injected downtime. Compares FIFO, earliest-due-date (EDD), and a price-aware urgency heuristic, including a 12-seed benchmark.

Python 3.11+, no third-party runtime dependencies:

```bash
python -m shiftopt.server
python -m unittest discover -s tests -v
```

Open http://127.0.0.1:4219. JSON API: `/api/report?seed=57`.

**Limitations:** Synthetic single-machine model; simplistic tariffs, preemption after outages, no changeovers, machine wear, job precedence, inventory, workforce or measured industrial economics. Lower modeled electricity cost does not establish actual savings or overall schedule quality.
