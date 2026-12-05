# Engineering and QA

Data flow: synthetic student records → course registrations → configurable eligibility review flags → greedy resource-constrained scheduler → constraint validator → date sheet/attendance CSVs → dashboard.

The timetable algorithm prioritizes courses with larger eligible cohorts, selecting a free slot, faculty and room where every eligible student's other registered exams avoid conflict. It explicitly records unscheduled examinations when resources or capacity are insufficient. Room and faculty constraints are hard requirements; the attendance threshold is a demonstration parameter, not an official institutional policy.

Before real deployment: confirm source-of-truth records, per-programme eligibility and resit policies, classroom availability, invigilator qualifications, break durations, secure roles, encryption, retention, audit logging, UMS integration and sign-off workflows. Benchmark with institution-provided synthetic/anonymized cases and test edge conditions.
