# Sensor fault scenarios

Test these input conditions independently:

1. Both sensors present and agree on bracket detection.
2. Both sensors healthy but disagree.
3. One sensor signal remains stale beyond maximum allowable age.
4. One sensor reports no data or unknown state.
5. One sensor is marked unhealthy.
6. A timestamp is in the future relative to the declared observation time.
7. A source reference is blank.
8. Multiple configured sensors accidentally reuse the same name.

No sensor wiring is implemented. Health and timestamps are user-provided test data, not independent hardware diagnostics.
