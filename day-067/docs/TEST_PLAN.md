# Test strategy

Run `python -m unittest discover -s tests -v`.

GripCheck cases include combined mass, design margin, rated load, gravity moment, limiting wrist moment, missing moment rating, multi-mass scenario sweep, negative mass, zero-rated robot payload, invalid working fraction, nonfinite input, and negative sweep data.

RevisionRadar cases include identical values, changed values, added/removed keys, ambiguous duplicate identifiers, normalization, invalid keys, numerical delta, zero baseline, nonnumeric values and missing/correct source strings.

Tests are model-level regression checks; they do not certify an OEM load chart, production CAD integration, correct source extraction, or any real machine installation.
