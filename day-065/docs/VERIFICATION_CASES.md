# Reproducible verification scenarios

1. Set CNC-3 to 55s machining / 30s exchange: expect 85s per cycle.
2. Reduce hypothetical exchange to 20s: expect 10s saved per cycle, before considering limitations.
3. Set machining to zero: expect input rejection.
4. Set defects greater than cycles: expect input rejection.
5. Set all process gate signals true: expect transfer permitted in simulation.
6. Set door_open false: expect blocked transfer and `door_open` in missing list.
7. Supply correct field with citation: expect verified.
8. Supply correct field without citation: expect uncited.
9. Supply wrong value: expect mismatch.
10. Supply duplicate extracted key: expect duplicate.
11. Supply absent reference key: expect missing.
12. Submit false claim value against source ledger: expect contradicted.

Run `python -m unittest discover -s tests -v` for the automated checks.
