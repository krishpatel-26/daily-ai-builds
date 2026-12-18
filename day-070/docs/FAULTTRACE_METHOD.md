# Alarm processing method

An alarm event contains a timestamp in seconds, an alarm code, and a source string identifying the log entry.

The engine validates entry structure, notes missing source references and unknown codes, and reports non-monotonic timestamp order. It then sorts valid events by time for incident grouping.

Two consecutive alarms belong to one incident window if their time difference does not exceed the configured number of seconds. Long gaps start new windows.

For each window, candidate symptoms are sorted by alarm severity (descending), repetition frequency (descending), and occurrence order. Results include source evidence strings and a warning against assuming physical causality.
