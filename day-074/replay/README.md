# Weekly regression checks

These fixtures preserve the behavior of the daily gold and silver simulator at revision `07e7415`. They are generated snapshots of a historical calculation. A match detects software stability. It provides no additional evidence for a trading edge.

## Run from day-074

```sh
node replay/cli.js --offline
node --test tests/*.test.js
```

The offline check reads the committed JSON Lines files. It validates the Monday calendar, session counts, exposure, fee signs, gross-to-net accounting and study boundaries. The tests include deliberate mutations. No credentials, quotes or network are needed for this step.

To recompute every field, install the dependencies and rebuild the pinned panel as described in the [study guide](../README.md). The hourly archive is unnecessary.

```sh
python -m pip install -r requirements.txt
python archive.py
node replay/cli.js --check
```

The full check requires the study's original SHA-256 for the daily CSV. It reruns four paths over each complete window. A mismatch reports the first week, research period, scenario, field and differing values. To inspect a proposed baseline change, write a candidate file outside the reference directory and review the diff before accepting it.

```sh
mkdir -p out
node replay/cli.js --emit > out/candidate.jsonl
cat replay/weeks/*.jsonl > out/reference.jsonl
git diff --no-index out/reference.jsonl out/candidate.jsonl
```

## Reading a row

Each of the 988 records belongs to the ISO year containing its Thursday. The first key is 2007-12-31 because the first session was Tuesday, 2008-01-01. The final key is the single session on 2026-11-30. The week of 2015-12-28 spans two accounts, so it has two entries in `parts`. The three study windows cover 2,078, 1,292 and 1,526 sessions respectively.

A window starts at one dollar and closes all positions at its end. A week inherits outstanding quantities, financing and the prior equity peak. Every segment records its first and last session, count `n` and four combined-metal paths.

| Key | Assumption |
| --- | --- |
| trend | Original signed rule with one-session execution lag |
| matched | Original long-only control with matched target magnitudes |
| stress | Twice the trading charges and financing rates |
| delay | Original charges with a two-session execution lag |

All values below except fill counts are integers in units of 10⁻⁸. Divide by 10,000 for basis points. The common denominator for the first five fields is equity immediately before the segment's first mark.

| Field | Value |
| --- | --- |
| net | End equity divided by opening equity, less one |
| gold, silver | Each metal's summed signed gross P&L, divided by opening equity |
| fees, carry | Execution charges and financing respectively, divided by opening equity |
| floor | Lowest observed drawdown relative to the window's running peak |
| gross | Maximum sum of absolute post-fill weights at a close |
| fills | Number of nonzero trades across both instruments |

Independent rounding can leave a residual of two units in the attribution identity. The full replay compares the stored integers exactly. A floating-point difference near a rounding boundary merits review before any fixture update.

## Reconstruct the accounts

Run `npm run summary` for the twelve accounts or `node replay/summary.js --json` for the [machine-readable snapshot](accounts.json). Use `npm run audit` for the offline check and `npm run replay` for full recomputation with the pinned CSV.

The report compounds the stored returns within each study window. It converts each week’s fees, financing and gross contributions into cash flows using equity at the start of that segment. Growth is cumulative over the window. The cost columns in the terminal use a hypothetical $10,000 starting balance. The JSON uses fractions of initial equity. Rounding the weekly records leaves a small residual. The test suite checks each residual against a one-cent tolerance on the example balance. The original daily ledger remains the reference for exact balances.

## Provenance

The December 24 import uses one automated commit per weekly record. The commit body gives the net changes for all four simulations. Review the files together with `git diff 07e7415 HEAD -- day-074/replay` from the repository root. The imported records contain aggregate simulation outputs only.

The snapshots come from the same simulator being tested. The [independent Python check](../tests/reconcile.py) separately rebuilds cash flows from the exported trades. The [study limitations](../docs/evidence.md) still apply.
