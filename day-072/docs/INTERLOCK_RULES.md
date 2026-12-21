# Process sequence rules

InterlockProof inspects a supplied event log for two illustrative process requests:

For unclamp_request = true, the preceding recorded process state must show machine_cycle_done, spindle_stopped, door_open and grip_confirmed all true.

For cycle_start_request = true, recorded robot_clear and chuck_released must both be true.

The audit flags timestamps decreasing relative to the previous parsed event, gaps exceeding the declared threshold, and malformed events.

These checks are neither comprehensive machine-control logic nor safety functions. They must not authorize physical unclamping, machining, movement or safeguard release.
