# RecordForge — Academic Data Reconciliation & Results Preview

Day 058/365 · UnifiedLane × university academic operations. An executable high-volume student-record reconciliation demo with deliberate data-quality defects. The results are entirely synthetic.

## Features
- Seeded student master of 650 synthetic students and roughly 2,500 synthetic marks rows.
- Detects unknown students, duplicate student/course records, invalid subjects, missing marks, nonnumeric/out-of-range marks.
- Does not silently choose between conflicting duplicate grades: it excludes those records and flags them for review.
- Produces exception queue, raw faculty-style CSV and *provisional* student results CSV.
- Local-only CSV upload endpoint (`POST /api/reconcile`) supporting supplied master and faculty records, in memory without persistence. The demo is not suitable for confidential real records.
- Configurable pass threshold, a result publication approval gate that refuses incomplete or invalid data, and responsive dashboard.

## Run
```
python -m recordforge.server
python -m unittest discover -s tests -v
```
Open http://127.0.0.1:4221; JSON endpoint `/api/report?count=650&pass_mark=40`.

## Critical caveats
This is rule-based automation with explainable anomaly flags, not trained machine learning. Real student records are not available and no Medhavi-specific grading, eligibility, privacy, UMS or certificate policy is assumed. The sample output is a review-only preview, not official results. No login, access control, institutional data persistence or production security: use demo-only synthetic records.

## Demo sequence
Inspect the data-quality report, download the exception CSV, show how conflicting records block publication and explain that the institution must explicitly approve its rules and final outputs.
