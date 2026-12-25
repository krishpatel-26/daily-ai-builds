# How to read the benchmarks

Reproduce the [saved counts](results.json) with `node benchmark.js` from the day-075 directory. The browser reruns the localization experiment with the current map and sliders. The results here use both sliders at 12%. All results use generated observations and trajectories.

## EchoNav

At the start a uniform distribution covers the marked cells. There is one hidden starting position. Heading is known, translation is exact, racks are fixed, and the robot occupies one cell. Each of eight beams counts clear grid steps up to four. Diagonals stop at blocked corners. These counts describe the grid and have no metric range calibration.

For each observed beam, the true bin receives likelihood 1 − error. Each of the four other bins receives error / 4. A dropped beam contributes no evidence. The update adds log likelihoods to log prior weights, subtracts the largest log score and normalizes. A lock requires posterior mass ≥ 0.985. The threshold is an internal decision rule. Correlated errors can make this posterior overconfident.

Breadth-first search explores displacements legal from every candidate, even those with very low probability. For each reachable cell the planner groups possible starts by their predicted noiseless scan. The entropy of those group weights gives the information obtainable from one **ideal** scan. Dividing by 1 + 0.28 × distance penalizes travel. This is a heuristic. It omits future noise and evidence from intermediate cells. Only the first step is executed and the robot replans. A zero-step plan means rescan. If no view within eight moves can partition the candidates, the policy abstains. That local decision does not prove global impossibility on arbitrary maps.

The baseline samples uniformly among legal steps, avoiding an immediate reversal when another move exists. Each pair uses the same start, beam error draws and dropout draws. The explorer uses a separate random stream. For each layout, seeds 75000 through 75299 cycle the true start across A, B and C. Every episode has at most 15 scans including the first. Correct and wrong counts refer to the first lock. Medians include only correct cases and must be read together with failures.

| Layout | Policy | Correct | Wrong | Unresolved | Median scans |
| --- | --- | ---: | ---: | ---: | ---: |
| Twin racks | Active | 300 | 0 | 0 | 5 |
| Twin racks | Random | 198 | 1 | 101 | 9 |
| Freight depot | Active | 299 | 1 | 0 | 4 |
| Freight depot | Random | 273 | 1 | 26 | 7 |
| Perfect symmetry | Active | 0 | 0 | 300 | — |
| Perfect symmetry | Random | 0 | 0 | 300 | — |

Two maps favor informative motion. The third deliberately copies three isolated rooms. No range measurement can distinguish corresponding cells. A warehouse with unknown yaw, people, wheel drift or map errors is outside this evaluation.

## DriftLens

Each example contains a 20-sample window of 10 Hz increments. Four residual streams describe wheel versus scan travel and each pairwise yaw disagreement. Absolute mean and RMS on each stream give eight inputs. Four more are the silent scan fraction, mean absolute wheel and scan speeds, and relative travel disagreement. Feature extraction only reads through the selected sample. Mean class fractions from 31 randomized trees form the reported scores.

Training uses 48 trajectories per class, four non-overlapping windows per trajectory, 768 windows in total. The seeds are 1000 + 200 × class index + run index. The bootstrap resamples whole trajectories. Each split tests four random features, up to ten threshold candidates per feature, at least four examples per branch and maximum depth seven. The split criterion is weighted Gini impurity.

The classifier can flag an example for review. Triggers include high speeds, little translation, simultaneous large discrepancies or a winning score below 0.70. A review is counted separately even if the leading class was correct. These heuristic checks can miss combinations of faults. The probabilities are uncalibrated.

For each test condition there are 100 fresh trajectories per class. Seeds use base 20000 or 30000 plus 1000 × class index and run index. One window ends 49 samples after the segment starts. This evaluates established events, with no claim about detection latency, false alarms per hour or fault onset performance.

| Condition | Correct | Incorrect | Review | Correct / all |
| --- | ---: | ---: | ---: | ---: |
| Matched simulator | 397 | 1 | 2 | 99.25% |
| Shifted simulator | 257 | 15 | 128 | 64.25% |

The shifted generator increases sensor noise and wheel scale variation. It lowers the range of slip and gyro offset severity, and restores a scan periodically during a freeze. Mixed and stationary traces are separate demonstrations outside the four-class test. The generator models only a small set of errors, and its exact-zero freeze signature is especially artificial. A real machine can produce similar symptoms through time alignment errors, extrinsic offsets, backlash or scan matching failure. Compare with independently labelled recordings before drawing any diagnostic conclusions.
