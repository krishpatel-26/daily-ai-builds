# Day 074 | Metals research protocol

This file fixes the primary experiment before calculating strategy performance. It is a retrospective historical study. That leaves historical hindsight, vendor errors and publication bias possible even when parameters are fixed.

**Question.** After costs, do direction changes based on three trailing trends add value over simply keeping the same target magnitudes long? Evaluate the combined gold and silver portfolio first. The single-metal runs and passive comparison are diagnostics. Do not substitute a winning subperiod or single metal for the primary result.

## Data and time

Use paired daily XAU/USD and XAG/USD closes from the bunqi OANDA-labeled archives. Take the UTC day after each 21:00 or 22:00 UTC bar start as the session date. Drop weekend labels and join the two calendars without filling gaps. Stop on nonpositive prices, duplicates and gaps over seven days. End on 30 November 2026, the last complete month available to this study. History before 2008 warms up trailing features.

Each window begins flat, can use earlier observations for signals, and liquidates at the final close.

| Window | Start | End |
| --- | --- | --- |
| Development | 2008-01-01 | 2015-12-31 |
| Validation | 2016-01-01 | 2020-12-31 |
| Holdout | 2021-01-01 | 2026-11-30 |

## Frozen rule

1. At close t, average the signs of the metal's 63, 126 and 252 session returns. Mixed votes reduce exposure to one third. A tie contributes zero.
2. Estimate daily second moments with 20 and 60 session half-lives. Use the larger annualized volatility for each leg, floored at 8%. Derive correlation from slow cross moments and shrink it 25% toward zero.
3. Normalize inverse volatility, then scale down for a 10% annual portfolio volatility budget using the all-long mix and nonnegative correlation. Cap gross target at 100% before multiplying by signed votes. Do not scale back up when the legs disagree.
4. Apply the previously observed targets at the following session close with a three percentage point per-leg trading band. A sign flip, a zero target or a breach of the gross bound triggers rebalancing. Hold fixed units between fills. Count actual turnover and charge final exits. This close is a modeling mark. Real fill prices may differ.
5. Charge one-way half spread of 2 bp in gold and 5 bp in silver plus 1 bp slippage in either instrument. Use a 5% annual cost on long notional and 2% on shorts, prorated by calendar days over 365. No interest on cash. All rates are illustrative assumptions, independent of the archive. Apply the same schedule to the long control and a passive equal-dollar entry held to the end.

## Falsification

The control uses the absolute value of each model target with its own drift and fills. Its realized volatility can differ. Compare paired daily net returns via a 20-session moving-block bootstrap, 4,000 draws, seed 74023. Report a two-sided percentile interval for annualized arithmetic excess. Also show doubled costs including financing, an extra session of execution delay, removing the five best net days and a zero-cost simulation.

Require positive validation and holdout net CAGR, positive stressed holdout CAGR and a positive lower 95% paired excess bound for the primary experiment to qualify for further forward testing. No optimization, no rule changes based on holdout performance, no live execution. A pass would still require fresh data and independent forward observation.
