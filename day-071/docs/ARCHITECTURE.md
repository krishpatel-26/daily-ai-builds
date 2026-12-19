# Architecture

Day 071 comprises two independent Python standard-library calculation engines, a local HTTP API and a browser UI using static HTML, CSS and JavaScript.

ShiftFlow accepts scheduled shift time, breaks, downtime, cycle seconds and yield, then calculates deterministic output for up to three shifts. SensorVote accepts digital sensor readings, sensor health, source labels and timestamps, then emits a consistency and evidence-quality decision.

The HTTP service binds to 127.0.0.1. It holds no database, performs no networking to manufacturing machinery and does not run any ML models. It is intentionally limited to demonstrable local engineering calculations.
