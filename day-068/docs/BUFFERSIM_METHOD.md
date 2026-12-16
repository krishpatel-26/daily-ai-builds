# BufferSim simulation method

Input parameters: arrivals, fixed arrival interval, upstream processing duration, downstream processing duration, finite intermediate buffer capacity and warmup time.

For each synthetic part: determine the arrival event; choose upstream start after resource availability; compute upstream completion; apply capacity or direct-handoff restrictions; schedule downstream processing when available; record handoff and completion. The engine reports a chronological event list.

Metrics include completed units, end-to-end model elapsed time, average part flow time, throughput in units/hour, accumulated upstream blocking, and accumulated waiting before upstream processing.

This is a **simplified** finite-buffer heuristic, not validated factory discrete-event software. Its buffer capacity interpretation depends on how scheduled downstream start times reserve space. Do not use results as site performance guarantees.
