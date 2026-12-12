# Data quality gates

Before accepting a station scenario, CycleTwin rejects nonpositive machining duration, negative exchange duration, negative cycle count, negative blocked time, negative defect count, and defect count exceeding cycle count. Zero cycles are permitted and return zero throughput.

ProofLedger rejects duplicated reference keys. Extracted duplicates are treated as ambiguous, not automatically selected. An extracted value is considered verified only if normalized content matches expected value **and** a nonempty source string exists.

The score is exact verified fields divided by number of reference fields. For zero reference fields, the implementation returns 1 by convention, not proof of genuine quality. Use an externally curated ground-truth set for meaningful performance claims.
