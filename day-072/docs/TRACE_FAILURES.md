# Example error detection

The synthetic event trace deliberately requests unclamping at time 3 seconds before receiving grip_confirmed at time 4 seconds. That sequence triggers UNCLAMP_PRECONDITION_FAILED.

The trace later sets robot_clear and chuck_released true before requesting cycle_start_request. That later request satisfies the selected normal-process prerequisites.

If a signal arrives as a numeric 1 instead of a true boolean, MALFORMED_EVENT is emitted. If time runs backwards, OUT_OF_ORDER is reported. A large gap reports TIMING_GAP.

These examples show the rule engine's behavior on controlled inputs. Real event log semantics depend on wiring, PLC scan order and synchronization.
