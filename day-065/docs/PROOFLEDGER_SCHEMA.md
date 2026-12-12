# ProofLedger input contract

Expected data must be an array of unique reference objects with `key` and `value`. Extracted data is an array of objects with `key`, `value`, and optional `source`.

Each reference key is classified as `verified`, `missing`, `duplicate`, `mismatch`, or `uncited`. Unexpected extracted keys appear in a separate list. Multiple extracted entries for a single expected key are not silently deduplicated.

Normalization collapses whitespace and case-folds string representations; it does not perform unit conversion, tolerance checking, semantic reasoning, or independent source validation.
