# Verification plan

Run `python -m unittest discover -s tests -v`.

The included 24 test cases cover:
- VisionGauge calibration fit, coordinate projection, dimension check, out-of-tolerance behavior, residual array length, insufficient point count, degeneracy, invalid coefficients, negative tolerance, nonfinite coordinates, general affine skew and correspondence count.
- FaultTrace empty stream, grouping, separation, repetitions, unknown code, missing evidence source, malformed event, out-of-order timestamps, severity ranking, invalid window, quality summary and catalog presence.

Test results from a separate source execution should be recorded before making any claim that this published revision passed. Synthetic tests are not independent industrial acceptance.
