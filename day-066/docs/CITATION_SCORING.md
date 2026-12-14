# Lexical evidence retrieval baseline

The `rank_candidates` function lowercases the question and passage text and tokenizes alphanumeric words of length two or more.

Each unique query word scores one point per occurrence in a passage, capped at three occurrences per word. Results are sorted by descending score and ascending passage ID and truncated to top_k. A score of zero is excluded from returned matches.

This baseline is lightweight, reproducible, and explainable. It is not SQLite FTS5, BM25, a neural reranker, or semantic vector retrieval. Accurate answers require stronger retrieval validation and independent source-level checking.
