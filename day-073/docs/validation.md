# Validation notes

## What the experiment measures

KitSight checks the visible class in each cell of a fixed 4 × 3 plan. The vision code gets pixel arrays. It never receives the synthetic part kind, random seed, lot, expected slot content or order history during classification. The plan enters only when comparing predictions with expected labels. A regression test reverses the plan to check that boundary.

1. For uploaded images, mark four grid corners clockwise. The app maps the unit square to the selected quadrilateral and samples RGB pixels with bilinear interpolation. The resulting grid contains twelve 160 × 160 cells.
2. Each cell uses a dark rim to estimate a luminance threshold. The largest four-connected foreground region defines the silhouette. Exposure, clearance, fragmentation, area and centering checks can reject the sample. Little foreground triggers an empty-slot warning.
3. The feature vector combines ten bands of radial occupancy, the magnitudes of the second, fourth and sixth harmonics of the outer edge, normalized area and radius. Magnitudes reduce sensitivity to in-plane rotation. Six regularly spaced flats help identify hex nuts.
4. The nearest example must be supported by at least three of the five nearest neighbors. Euclidean distance must be at most 0.72, with at least 0.22 separation from the nearest different class. These are engineering thresholds. Neighbor votes do not estimate a calibrated probability.
5. The example learns from 72 rendered crops, 24 per class, seeds 10–81. Uploaded reference mode learns from a single user-checked tray, four samples per class. The reference is trusted, so an incorrect reference can propagate mistakes.

## Reproduce the measurements

Run `node benchmark.js` on Node 20 or later. Each row below contains 100 distinct rendered cells. The first population uses seeds starting at 17001, the second at 22001. Stress samples increase brightness variation, noise, scale and offset. A separate development run produced a screw classified as a nut. Tightening the distance and separation limits made that case abstain. Its seed, 10035, is retained as a regression test outside these evaluation ranges.

| Population | Actual | Correct class or empty | Wrong named class | Review |
| --- | --- | ---: | ---: | ---: |
| Nominal | Screw | 100 | 0 | 0 |
| Nominal | Hex nut | 100 | 0 | 0 |
| Nominal | Washer | 100 | 0 | 0 |
| Nominal | Empty | 100 | 0 | 0 |
| Nominal | Unfamiliar square | — | 0 | 100 |
| Stress | Screw | 90 | 0 | 10 |
| Stress | Hex nut | 97 | 0 | 3 |
| Stress | Washer | 93 | 0 | 7 |
| Stress | Empty | 100 | 0 | 0 |
| Stress | Unfamiliar square | — | 0 | 100 |

On the stressed known parts, 280 of 300 received the correct label and 20 went to review. Separately, 100 empty slots registered empty and 100 squares went to review. This checks pipeline behavior within one renderer. Both training and evaluation share its geometry, materials and lighting model. Physical-camera accuracy is unmeasured. The photo integration test exports and reimports generated PNGs.

## Traceability checks

The demo generates 1,000 order records and permutes them into synthetic feeder groups. The size of each group is a scenario input. The algorithm must reconstruct membership from the CSV links. For N-17 the linked orders span two bins. There are 12 packed, 22 shipped and 3 returned. Six other orders use a bin with a missing input. The remaining 957 have no recorded path to N-17.

A topological sort rejects cycles across the entire graph. Two multi-source breadth-first traversals propagate known lot links and explicit data gaps independently. The queue stores a predecessor per reached node, so splits and merges count each order once. One shortest path is shown for each type of evidence. A positive link takes priority in the totals while separate gaps remain visible in that order's evidence. Reverse traversal lists every reachable lot and missing input for a selected order.

Indexing and reachability take O(V + E) time, plus sorting source IDs. Materializing witness paths adds their combined length. An accepted graph can have at most 25,000 rows, 20 parents per record and 64 assembly steps. The map shows the first 1,000 orders. Filters and CSV exports include all matching records. The CLI can trace several lots in one invocation.

## Before a physical pilot

Collect independent, manually labeled photos across cameras, backgrounds, lighting, angle, time and part batches. Keep test batches separate from training and tuning. Include similar washers, occlusions, stacked parts, empty pockets and out-of-plan objects. Track wrong parts accepted as matches, false holds and review workload separately. Measure them per part and per entire tray.

Reconcile lot fields against actual scan logs, returns and rework. A silently omitted link cannot be reconstructed. The selected feeder lot comes from the planned material record. A visible substitution alone cannot establish which lot actually supplied a misplaced part. Treat the exported list as a starting point for investigation. Neither tool issues release, hold or recall instructions.
