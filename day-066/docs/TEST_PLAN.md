# Automated test plan

Run `python -m unittest discover -s tests -v`.

QueuePilot tests cover schedule size, no overlapping resources, prerequisite completion order, empty input, single/multiple robots, FIFO selection, comparative output, duplicate IDs, missing prerequisites, cycles, invalid duration, and invalid robot count.

CitationGuard tests cover existing citations, unknown IDs, missing citation, abstention, duplicate source IDs, role override strings, cited injected sources, lexical ranking, no-match ranking, invalid top_k, and empty source evidence.

Initial local execution: 24/24 unit tests passed. The dashboard, health endpoint, demo endpoint, schedule POST, and audit POST were also smoke-tested. No browser automation or independent production evaluation is claimed.
