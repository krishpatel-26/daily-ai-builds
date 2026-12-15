# Traceability model

Each structured input field optionally retains a `source` reference, such as 'rev2 p4 table 1 row 3'. The comparison includes both source references alongside the old and new values.

The `check_sources` endpoint reports keys whose source strings are blank. It does not verify that the referenced page actually contains the value, nor does it bind to immutable source-document hashes.

A production traceability workflow should record document SHA-256, version ID, page coordinates, table ID, row number, ingestion timestamp, extraction method and human review decisions.
