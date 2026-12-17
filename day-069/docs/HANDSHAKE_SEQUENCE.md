# Illustrative handshake checks

The event-trace rules inspect two requests.

Before `unclamp_request=true`, the recorded process signals must show `cycle_done`, `spindle_stopped`, `tool_clear`, `door_open` and `part_gripped` all true.

Before `cycle_start_request=true`, the recorded process signals must show `robot_clear` and `machine_ready` true.

Event ordering must be nondecreasing, and signal values must be actual booleans. Malformed records are reported. There is no timeout model, freshness guarantee, PLC scan synchronization, physical motion confirmation or safety interlock validation.
