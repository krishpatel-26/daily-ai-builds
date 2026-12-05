# Engineering and quality methodology

Synthetic master registry and faculty marks → strict schema validation → student/course matching → duplicate quarantine → range checks → missing-course reconciliation → candidate grading → human-review gate → CSV exports.

The duplicate quarantine is fail-closed for student/course marks, and `validate_publish` cannot be bypassed by the dashboard because no real publishing endpoint exists. A truly production-grade deployment requires authenticated identities, role separation, immutable audit trail, import provenance, approved policy tables, programme-specific subject registration, re-exam handling, secure retention, backups, access controls, and end-to-end acceptance tests against institutional fixtures.

Possible AI extension, not currently implemented: document OCR with confidence thresholds and mandatory verification; explainable exception prioritization; evidence-grounded natural-language status queries. Do not allow an LLM to decide academic grades or edit student records unsupervised.
