# Run and demo

1. Install Python 3.10 or later.
2. Clone or download the day-066 folder.
3. On Windows double-click start_windows.bat; otherwise execute python app.py.
4. Open http://127.0.0.1:4266.
5. Change the robot count and rerun dispatch. Inspect job order and simulated makespan.
6. Edit CitationGuard's sample answer to include a nonexistent ID, e.g. [S99], and rerun. Observe INVALID_CITATION.
7. Cite [S2] to observe REVIEW_UNTRUSTED_SOURCE; S2 deliberately contains an instruction-injection example.
8. Run python -m unittest discover -s tests -v.

The server is local-only and has no hardware integration.
