# Architecture

Day 068 uses one localhost Python HTTP server exposing independent BufferSim and UnitGuard engines. Both engines are pure deterministic calculation modules with no database or cloud dependencies.

BufferSim is a two-stage job flow model, processing part arrivals and simulated completion/handoff events. It accepts line configuration as a dataclass and returns JSON serializable results.

UnitGuard uses the Decimal type and an explicit unit-to-dimension lookup table, rejects incompatible dimensions, and reconciles structured field records. Data input is not sourced directly from documents.

A small static HTML/CSS/JavaScript dashboard calls the JSON API; it can be started on Windows without installing Node, npm, OpenCV or external Python libraries.
