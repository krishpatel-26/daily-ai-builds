# Metals Lab | Evidence and interpretation
23 December 2026 · Day 074 · Krish Patel

## Decision

Keep both directional trading rules in research. The main model passed only the positive holdout growth check. It failed validation, the doubled-cost test and the lower confidence bound on excess return. The intraday idea lost money at the assumed costs. None of the results establishes a live trading advantage.

The [primary design](protocol.md) was published in [commit b28d731](https://github.com/krishpatel-26/daily-ai-builds/commit/b28d73143104471fc103619dad11ca2f7f34a001) before strategy performance was calculated. Data structures, coverage and quality had already been checked. This is a fixed historical split, with no search over model parameters. It is not a prospective trial. The [hourly study](session-protocol.md) was specified separately after the first result.

## Daily test

The portfolio votes on direction at 63, 126 and 252 trading sessions, with weaker positions when votes disagree. Fast and slow volatility, a correlation adjustment and a cap on target notional constrain exposure. The long control takes the absolute value of every model target. This isolates the value of shorting more closely than an unscaled passive portfolio would. Actual returns differ in risk, execution and financing. Models start flat independently for every window.

| Historical sample | Net CAGR | Max drawdown | Double-cost CAGR | Long control CAGR | Control drawdown | Control at double costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development 2008–15 | 2.91% | −13.96% | 1.24% | −1.43% | −34.21% | −3.38% |
| Validation 2016–20 | −0.17% | −15.42% | −2.62% | 3.31% | −16.20% | 0.49% |
| Holdout, both metals | 1.74% | −26.33% | −0.34% | 4.62% | −14.50% | 2.32% |
| Holdout, gold alone | 3.14% | −21.60% | 0.84% | 5.80% | −13.59% | 3.27% |
| Holdout, silver alone | −0.62% | −29.77% | −2.01% | 1.95% | −15.83% | 0.43% |

The holdout contains 1,525 return intervals from 4 January 2021 to 30 November 2026. CAGR is compounded annual growth. Maximum drawdown measures the worst peak-to-trough decline at daily marks. Price movement within a day can be worse.

**The direction signal underperformed.** The main portfolio produced 8.39% annualized volatility and a 0.24 Sharpe ratio at zero cash yield. Its control produced 8.63% and 0.55 respectively. Their paired annualized arithmetic difference was −2.75 percentage points. The 95% moving-block interval ran from −9.09 to +2.71 points with 4,000 draws. At 5- and 60-session blocks, additional diagnostic intervals were [−9.46, +4.02] and [−8.76, +1.10]. None identifies a reliable advantage. Arithmetic excess and the difference in CAGRs answer different questions.

**What happened to a hypothetical $10,000?** Gross gold P&L of $1,560.57 and silver P&L of $582.72 were reduced by $236.02 of execution costs and $835.62 of financing. Rounding explains a one-cent difference. Final equity was $11,071.64. The control finished at $13,056.01. The worst daily interval lost 5.00%. The deepest drawdown reached its trough on 13 February 2024 and recovered on 13 October 2025.

**Concentration matters.** The trend portfolio lost money in 2021, 2022 and 2023, then gained 6.03% in 2024, 32.59% in 2025 and 2.99% through November 2026. A post-test check that compounds the non-2025 returns alone gives −16.50% in total. This is a hindsight sensitivity exercise. The predeclared check setting the five best intervals to zero leaves 0.24% CAGR. An extra session of fill delay produces 2.83% CAGR. With zero costs the model produced 4.06% CAGR. None of the alternatives replaces the original rule.

The strongest single-metal control in this table is an exploratory comparator. Its gold-only development result was negative, and it was never selected prospectively. There is no basis here to treat 5.80% as an expected return.

## Intraday gold

Test a scheduled 00:00 to 08:00 UTC gold trade, equivalent to 05:30 to 13:30 IST. Each day has one unlevered full-notional entry and one exit. The fixed-cost adjustment for gross price ratio g and one-way cost c is g × (1 − c) / (1 + c). At the geometric mean gross ratio G, the round-trip break-even assumption in basis points is 20,000 × (G − 1) / (G + 1).

| Period | Pairs of hourly marks | Gross CAGR | Net CAGR | Break-even round trip |
| --- | ---: | ---: | ---: | ---: |
| Entire window, 2 Jan 2015 – 27 Nov 2026 | 3,071 | 3.34% | −11.48% | 1.27 bp |
| Earlier than Wei sample | 2,462 | 2.10% | −12.54% | 0.81 bp |
| Overlap with Wei sample | 529 | 11.00% | −4.96% | 4.03 bp |
| After Wei sample | 80 | −6.60% | −20.36% | −2.57 bp |

The final row is under four months, so annualization magnifies its loss. A negative break-even figure means even free execution lost money. On the full sample, gross arithmetic return averaged 1.40 bp per session. After a modeled 6 bp round trip it averaged −4.60 bp. The net win rate was 44.38%. The 95% moving-block interval for annualized arithmetic return versus zero cash was −15.58% to −7.79%. A 1.27 bp break-even is roughly $1.27 of total trading cost per $10,000 of notional. It describes the sample, without a margin of safety or a profit forecast.

## Assumptions to replace

- Daily model one-way half spreads are 2 bp for gold and 5 bp for silver. Slippage adds 1 bp per side. With no other fees, a flat-price round trip costs approximately 6 bp in gold and 12 bp in silver.
- Illustrative annual funding charges are 5% on longs and 2% on shorts, using previous marked notional and elapsed calendar days. Real carry can vary or be a credit. An [example of metal financing mechanics](https://help.oanda.com/au/en/faqs/financing-costs.htm) explains why funding matters. The assumptions used here are independent of that provider's quotes.
- Estimate your one-way half spread in basis points with 5,000 × (ask − bid) / midpoint. Add measured slippage and per-side commissions in basis points. Include charges once only. A data feed containing only one price cannot establish historical bid/ask fills.
- The simulation assumes fixed units between fills, mark-to-market P&L, continuous quantities, no tax, no borrow constraints, no idle cash income and no liquidation by a broker. It does not model changing spreads at news events or the rollover hour. Initial execution is included in the first return interval and the terminal exit in the last. The passive illustration is a financed equal-dollar entry with no interim rebalancing. It can drift above 100% exposure relative to remaining equity.
- Gross target weight is capped at 100% for the active strategies. A volatile move can exceed that bound between observations. The 10% sizing input is a forecast budget, never a guaranteed loss limit. The block procedure assumes that resampling short historical segments approximates dependence. It cannot model a new regime or unseen tail events.

## Provenance and limitations

The inputs are community-hosted [XAU/USD](https://huggingface.co/datasets/bunqi/OANDA_XAUUSD_Gold) and [XAG/USD](https://huggingface.co/datasets/bunqi/OANDA_XAGUSD_Silver) price histories labeled OANDA. The snapshot IDs are pinned in the importer. No live account access or broker-certified fill data was used. Times are interpreted as UTC bar starts. Daily records at 21:00 or 22:00 UTC receive the following calendar date. The weekday filters removed 361 gold and 281 silver weekend labels and three unpaired dates. No imputation. The resulting 5,361 pairs start 20 March 2006. The import checks OHLC integrity and flags outsized returns without trimming them.

The intraday importer reads 143 monthly files. Three dates contained only one expected mark, 7 March 2019, 13 January 2020 and 30 November 2026. Missing exits could be costly in actual trading. All such dates are omitted, as are dates without either mark. The last complete session was 27 November 2026. This is a descriptive study of observed pairs, with possible selection bias.

## What the papers changed

- [Moskowitz, Ooi & Pedersen, 2012, Time series momentum](https://doi.org/10.1016/j.jfineco.2011.11.003). Return signs and volatility scaling motivate the model. The paper studies diversified futures excess returns. Two spot-like histories and daily execution make this an adaptation.
- [Kim, Tse & Wald, 2016, Time series momentum and volatility scaling](https://doi.org/10.1016/j.finmar.2016.05.003). A scaled long control tests whether direction adds anything beyond position sizing.
- [Schweikert, 2018, Are gold and silver cointegrated?](https://doi.org/10.1016/j.jbankfin.2017.11.010). State-dependent relationships make a permanent equilibrium gold/silver ratio a weak default assumption.
- [Batten et al., 2018, Does intraday technical trading have predictive power in precious metal markets?](https://doi.org/10.1016/j.intfin.2017.06.005). Market-specific results and the danger of selecting parameters after the fact motivate separate diagnostics and the fixed rule.
- [Blose & Gondhalekar, 2014, Overnight gold returns](https://doi.org/10.1080/13504851.2014.922661) and [Wei, 2026, working paper](https://ssrn.com/abstract=7257240). Differences by trading session motivated the intraday test. Gross performance in a particular sample does not imply a tradable net return.
- [Künsch, 1989, The Jackknife and the Bootstrap for General Stationary Observations](https://doi.org/10.1214/aos/1176347265). Resample contiguous blocks of paired differences so nearby observations remain together. The chosen window and draw count are study choices.

## Forward work

Use a fresh paper log. Record every eligible trade before entry, including timestamp, planned stop risk, rule version, intended and simulated fill, fees and missed trades. Keep the rule fixed. Review the entire period, the worst losses and the effect of higher costs. A small positive average is weak evidence if the lower bound is negative or a few trades drive the result. None of these experiments authorizes or submits an order.
