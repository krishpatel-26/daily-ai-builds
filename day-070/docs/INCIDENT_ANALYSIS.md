# Interpreting incident windows

FaultTrace returns the count and start/end of each incident window and a ranked list of candidate observed symptoms.

A repeated grip feedback fault following an air-pressure alarm may suggest a useful investigation hypothesis, but sequence alone cannot prove pneumatic failure caused the grip fault.

Evidence-backed root-cause analysis should additionally consider machine state, operator interventions, sensor health, physical measurements, reset behavior and unaffected comparison cycles.

The current app does not implement causal modeling, machine fault trees, PLC log acquisition, or independent diagnosis. Results are structured aids for engineering review.
