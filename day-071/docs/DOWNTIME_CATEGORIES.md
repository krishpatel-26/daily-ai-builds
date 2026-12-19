# Downtime capture design

A realistic factory analysis should separate scheduled breaks, planned maintenance, unplanned mechanical stoppages, tool replacement, material shortages, quality checks, and robot/CNC handshake delays.

ShiftFlow currently uses a single aggregate downtime figure per shift. It does not classify recorded downtime events or automatically retrieve CNC controller timestamps.

For more reliable future measurements, capture event start/end times, machine ID, workpiece ID, signal state, operator notes, verified cause code and the responsible equipment boundary.
