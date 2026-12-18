# Evidence provenance checks

The event parser requires a source string for each valid alarm record and flags empty sources. These may refer to a hypothetical PLC log line, robot log entry or camera event.

A populated source string means only that a reference was supplied. It does not verify the content, timestamp trustworthiness, log authenticity or controller clock synchronization.

For stronger traceability, add log file hashes, monotonic event IDs, source-device identities, timestamp offsets and original raw-message retention. A production incident investigation must preserve chain of custody and review decisions.
