# Day 073 / 365 · KitSight + LotLens

**All 12 slots are occupied. Can you spot the wrong part?**

A hardware kit needs four screw heads, four hex nuts and four washers. One hex nut has been replaced by another washer. KitSight locates the substitution from pixels. LotLens follows the planned feeder lot through a separate set of material records to find orders worth reviewing.

Both apps work offline. The sample tray and order history are synthetic. The photo importer and CSV reader also accept your own files.

## Try the demo

Use Node.js 20 or later. There are no npm dependencies.

```sh
cd day-073
node build.js
```

Open **dist/KitSight-LotLens.html** in a modern browser. You can copy this one file to another computer. No server, account or API key is required. To run the unbundled code instead, serve this folder locally and open the web directory.

1. Select **Inspect all slots**. KitSight compares twelve crops against a five-neighbor classifier and finds a washer in B3. Choose any slot to compare its reference and observed images.
2. Choose **Trace planned lot N-17**. The packing record supplies the planned lot. The image cannot identify a material lot.
3. Inspect the chain from N-17 through BIN-21 and KIT-1042 to ORD-1042. Choose an amber square to examine a missing scan. Change the source lot to see a different set of orders.
4. Export the 43-row review CSV. There are 37 linked orders and 6 additional orders with incomplete records. A link indicates potential exposure. A human must verify each finding.
5. Try the control, two-fault and unfamiliar-part trays or export a JSON inspection report.

## KitSight · inspect your own tray

Select **Load photos**. First supply a trusted correct reference, then a different tray. Use an overhead shot with a dark, matte, evenly illuminated 4 × 3 grid. Each bright, centered part should span roughly 55–65% of a cell. Use the same layout and camera scale for both images. Select the four outer grid corners from top left clockwise or use the entire frame if already cropped.

The first row must contain four screw heads, the middle row four hex nuts and the bottom row four washers. Reference mode learns four examples per class directly from the first photo. An unfamiliar or ambiguous part may be sent to review. An empty warning can also mean poor contrast. Thread pitch, material, stacked items and dimensions are outside the model's scope. Your photographs stay in the local browser tab and have no automatic link to demo records.

To exercise the photo flow without a camera, save the control tray and the full-count tray with **Save PNG**. Use them in that order as reference and inspection photos.

## LotLens · trace your own records

Open **LotLens → Import CSV**. The top row must match the following example. Use a vertical bar to separate inputs. A question mark, blank non-lot parent list or missing reference represents a gap.

```csv
id,type,parents,stage
L1,lot,,
L2,lot,,
A1,assembly,L1|L2,
O1,order,A1,Packed
O2,order,?,Shipped
```

IDs are unique and case-sensitive. Use 1–48 ASCII letters, digits, periods, colons, hyphens or underscores, starting with a letter or digit. Types are lot, assembly and order. Leave stage blank except for orders, which use Packed, Shipped or Returned. Orders are terminal. The tool rejects malformed input, duplicates and cycles.

Run LotLens headlessly with one or more source lots. Summaries go to standard error. CSV goes to standard output.

```sh
node cli.js --sample > records.csv
node cli.js records.csv N-17 > review.csv
node cli.js records.csv N-17 W-09 > combined.csv
```

## Verification

```sh
node --test tests/*.test.js
node benchmark.js
```

The optional browser suite uses Python with Playwright and Chromium. After building, run `python tests/browser.py`. Set CHROME_PATH to an existing Chromium executable if necessary. The suite tests both imports, file exports, invalid data, multiple screen sizes and offline behavior.

[Validation notes and measured results](docs/validation.md) cover the 1,000 generated image samples, thresholds, graph traversal, limitations and a physical validation plan. The prototypes have no live factory integration or measured field accuracy.
