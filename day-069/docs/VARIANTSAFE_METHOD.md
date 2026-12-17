# VariantSafe decision rules

In the illustrative application, the EV part is assumed to have no top bracket; the non-EV part has a bracket.

An input observation includes selected program mode, bracket detection state, sensor health, part presence and detection confidence.

The `cross_check` policy compares the selected mode with sensed variant and flags disagreement.
The `ev_guard` policy flags bracket-present input only when EV mode is selected, plus generic sensor/part-quality issues.
The `auto_proposal` policy produces a suggested variant but never commands switching or approves movement.

Unknown detection, unhealthy sensor, low confidence and missing part inputs trigger review. These are logical application checks—not safeguarding or collision prevention.
