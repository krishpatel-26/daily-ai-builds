# Day 074 / 365 · Metals Lab
### Can a gold and silver rule pay its trading costs?

An offline research workstation for XAU/USD and XAG/USD. It includes two historical experiments, a paper position calculator and a trade-log analyzer. There are no broker connections, credentials, order routes or live trade recommendations.

**Verdict.** The combined trend model failed three of four predefined checks. The gold morning-session trade lost money at the assumed costs. Both results, including the underperforming periods, are reproducible.

| Experiment | Key result |
| --- | --- |
| Combined trend, Jan 2021 through Nov 2026 | 1.74% net CAGR, −26.33% maximum drawdown |
| Matched long-only control | 4.62% net CAGR, −14.50% maximum drawdown |
| Combined trend at double costs | −0.34% CAGR |
| Gold 00:00–08:00 UTC, 3,071 paired sessions | 3.34% gross CAGR, −11.48% after an assumed 6 bp round trip |

[Research evidence and references](docs/evidence.md) · [Original daily protocol](docs/protocol.md) · [Exploratory session test](docs/session-protocol.md)

## Reproduce the study

Use Node.js 20+ and Python 3.10+ with PyArrow. Run these commands from this directory. The two Python importers read pinned public archives into a local cache. The hourly series uses 143 monthly files, so the initial run may take several minutes. Rerun an interrupted import to reuse completed downloads.

```sh
python -m pip install -r requirements.txt
python archive.py
python sessions.py
node cli.js
node build.js
```

Open **dist/MetalsLab.html** in a browser. No server is needed. The bundle contains rebased daily levels and hourly return ratios. The builder verifies both historical input files against the original digests. The repository excludes market data, generated reports and personal logs.

- **Daily study** compares long and short trend positions with the same target magnitudes held long. Change the instrument, date window or fee estimates. Export the active ledger. The original result stays visible.
- **Gold session** shows the difference between a gross pattern and net compound growth. Move the round-trip cost slider toward the break-even level. This experiment is separate from the daily strategy.
- **Position size** takes hypothetical USD quotes and contract terms. It rounds down under the loss budget and a one-times notional ceiling. Price gaps can exceed the planned loss.
- **Trade log** measures net expectancy in units of initial risk. It estimates uncertainty with blocks of active dates when at least 40 dates are supplied. The date threshold enables a calculation, without certifying sample adequacy.

## Your own daily and trade data

A custom paired file needs at least 320 matching weekday sessions in ascending order, UTF-8, with completed daily closing prices at one common cut. As a second option the browser accepts two separate files containing date and close, including tab-delimited daily MT-style exports. It rejects unmatched calendars and duplicate dates.

```csv
date,xauusd,xagusd
2024-01-02,2000.00,24.00
2024-01-03,2012.00,24.10
```

The numbers above only illustrate the format. The custom CLI needs at least 254 earlier sessions before the chosen start and enough evaluation rows for resampling. Give a new output directory for each run.

```sh
node cli.js my-daily.csv my-results 2021-01-01 2025-12-31
node cli.js --journal my-trades.csv
```

For a journal, use one row per closed trade ordered by open date. Use net economic costs only once. If P&L already incorporates the spread, do not charge the spread a second time.

```csv
date,symbol,gross_usd,cost_usd,risk_usd
2026-03-04,XAUUSD,42,3,25
2026-03-05,XAGUSD,-18,2,20
```

Results include normalized USD ledgers, simulated trade amounts, financing, execution charges, daily returns, equity, drawdown, JSON summaries and intraday results. The CLI writes one file for each daily portfolio and control. A value of 1.0 in a ledger means one dollar per dollar of starting equity. A positive trade amount is a purchase and a negative amount is a sale.

## Verification

The [weekly regression catalog](replay/README.md) covers 988 calendar weeks and four daily simulation paths. Run `node replay/cli.js --offline` to check the saved records or `node replay/cli.js --check` after importing the pinned daily CSV to recompute them. The command `npm run summary` reconstructs returns, financing and execution costs for all twelve accounts from the saved records.

```sh
node --test tests/*.test.js
python tests/reconcile.py
```

The first command uses deterministic fixtures with no network access. The second requires the full reference CLI outputs. It reconstructs each portfolio from the trade amounts, market moves and cost assumptions, then checks the intraday result independently. Optional browser tests require Playwright and Chromium. After building the report and running the CLI, run `python tests/browser.py` with CHROME_PATH set to a local Chromium executable if needed.

The designs are retrospective and do not demonstrate future profitability. Assumptions and limitations are documented in the [evidence report](docs/evidence.md).
