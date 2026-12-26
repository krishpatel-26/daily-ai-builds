# PatchIQ model

Each lane has five eight-row segments. Adjacent segments share edge weights of 0.8 and 0.2. Tiny fan contributions below 0.00001 are dropped. Starting at zero, cyclic coordinate descent minimizes the squared deviations from 1.00. For each segment, divide the dot product of its footprint and residual by the squared footprint norm, add to the current dose and clip to the permitted interval. Stop at 50 iterations or maximum change below 1e-7.

Uniform correction uses the optimized mean dose on every segment. Both have equal summed input. Deposited coverage can differ at panel edges. The second coat assumes restored delivery. This objective does not directly maximize the share between 0.90 and 1.10. Material already deposited cannot be removed. All outcomes in results.json are simulated.
