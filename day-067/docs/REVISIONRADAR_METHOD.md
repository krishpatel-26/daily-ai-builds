# RevisionRadar comparison method

Each input revision is an array of objects with `key`, `value`, and optional `source`. Keys act as exact identifiers. For each unioned key, RevisionRadar reports:

* ADDED — key appears only in the new revision.
* REMOVED — key appears only in the old revision.
* CHANGED — unique keys in both revisions but normalized values differ.
* UNCHANGED — normalized strings are equal after trimming, whitespace collapse and case folding.
* AMBIGUOUS_DUPLICATES — either revision contains repeated instances of a key.

Ambiguous keys are never silently chosen. Retained old/new source strings provide traceability, but they are user-supplied labels, not independently checked PDF coordinates.
