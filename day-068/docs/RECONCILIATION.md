# Field-by-field engineering reconciliation

Input reference rows contain unique key, value and unit fields. Extracted rows additionally carry optional source labels.

Each referenced key is classified:
MATCH — converted numeric value within relative tolerance and nonempty citation;
OUT_OF_TOLERANCE — incompatible numeric magnitude after compatible conversion;
INCOMPATIBLE_UNIT — unknown unit, wrong dimension, malformed numeric magnitude or missing unit;
MISSING — no matching extracted key;
DUPLICATE — more than one extracted row shares the same key;
MISSING_CITATION — values match but source label is empty.

Unexpected extracted identifiers are reported separately. Relative tolerance defaults to 0.001. Tolerance is relative to the reference magnitude with a very small floor for near-zero values. This is not measurement-uncertainty propagation.
