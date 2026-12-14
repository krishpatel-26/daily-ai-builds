# Evidence and automation limitations

QueuePilot uses a greedy non-preemptive heuristic. It enforces machine/robot exclusivity and job prerequisites but does not guarantee the globally minimum makespan. Machine occupancy represents exclusive assignment for the full job duration, not actual CNC processes, and is not safety-rated.

CitationGuard checks whether a cited identifier exists among provided passages. That **does not** mean the cited passage supports the answer. Its injection detection uses four regular expression patterns; it is not a complete prompt-injection defense. Its lexical scorer is not BM25, embedding search, or semantic reasoning.

Demonstration inputs are synthetic. Do not use these prototypes to run machinery, approve factory safety, or certify extracted facts.
