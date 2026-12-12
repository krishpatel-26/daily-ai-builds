# Handshake gate (simulation only)

The `handshake` function requires all of the following truthy *boolean true* states: `cycle_done`, `spindle_stopped`, `tool_clear`, `exchange_position`, `door_open`, `outfeed_available`, `robot_link_fresh`.

Missing or false conditions are returned as a list. The model deliberately returns a blocked result when the demo has `door_open=false`.

This function is not a safety system. It does not implement hardware-rated guard circuits, E-stop chains, safe motion, watchdogs, interlock certification, PLC scan timing, stale transaction rejection, or robot/CNC control.
