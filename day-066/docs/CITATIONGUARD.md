# CitationGuard engineering overview

Input: a question, a proposed answer, and an array of evidence passages carrying unique nonempty source IDs.

The auditor extracts bracketed source IDs from the answer and compares them against the known passage identifiers. It reports:
- INVALID_CITATION if an unknown citation exists.
- REVIEW_UNTRUSTED_SOURCE when the answer cites a passage flagged for suspicious instructions.
- UNCITED_ANSWER for an uncited answer that does not clearly abstain.
- ABSTAINED for a recognizable evidence-insufficiency response.
- CITATIONS_EXIST_NOT_PROVEN when cited IDs exist and the earlier checks do not fail.

**CITATIONS_EXIST_NOT_PROVEN is not factual verification.** It only establishes that the referenced IDs exist.
