# Pre-registration — Earnings Call Tone study

Written and committed on 2026-12-01, **before any stock return was computed**. Everything below is
fixed; any analysis not listed here is reported as **exploratory**.

## Inputs (already frozen)
- Hedge word list: `config/hedge_words.txt`, frozen at commit `efc165a`.
- Calls: `results/call_measures.parquet` — 25,847 usable calls dated 2010-01-01 to 2024-12-31
  (funnel in `results/funnel.json`); 22,974 have prices on day 0 and the day before
  (`results/price_coverage.json`).
- AI sample: `data/ai_sample.csv` — 200 calls, seed 2026, priced calls dated 2015–2024; leak-check
  and consistency-check subsets of 20 each (seed 2027). Empty company names in the dataset were
  filled (other calls of the same symbol, else the Yahoo Finance name) only so they can be hidden
  from the AI.

## Window decision
Time check: 10/10 known calls fall in the expected session (AAPL, MSFT, NVDA, GOOGL, META after
close; JPM, WMT, JNJ, PG, KO before open). Calls with unknown time (00:00, or an hour outside
07:00–18:59 ET): 2.09% ≤ 20%. Therefore:

WINDOW_MODE = "session"

- Day 0: call before 16:00 ET → the call date; call at/after 16:00 → next trading day; non-trading
  dates → next trading day. Days are trading days of SPY's price calendar.
- Calls with unknown time use a 2-day window: R0 = close of day −1 → close of day +1 around the call
  date, drift from close of day +2 to close of day +20.
- **R0** (reaction) = stock return close(day −1) → close(day 0) minus SPY return over the same span.
  Simple excess return, no beta. Prices: yfinance auto-adjusted closes.
- **R_drift** = stock minus SPY, close(day 1) → close(day 20).

## Hypotheses and primary statistics
| # | Question | Primary statistic | Pass rule |
|---|---|---|---|
| H1 | More hedging in Q&A answers ↔ worse first reaction? | Spearman ρ(hedge_qa_z, R0), all priced calls | p < 0.0167 |
| H2 | Does hedging relate to drift after the first reaction? | OLS R_drift ~ hedge_qa_z + R0 + year dummies, SEs clustered by company; t-test on hedge_qa_z | p < 0.0167 |
| H3 | AI Q&A confidence ↔ first reaction? | Spearman ρ(confidence_qa, R0), the 200 AI calls | p < 0.0167 |
| H4 | Sanity: AI confidence vs word count | Spearman ρ(confidence_qa, hedge_qa_z) — expected negative | reported only |

- α = 0.05, Bonferroni across H1–H3 → p < 0.0167.
- hedge_qa_z = hedge_qa standardised within each calendar year.
- The H1 quintile spread (mean R0 of top − bottom hedge quintile, bootstrap 95% CI, 2,000
  resamples, seed 2026) is descriptive, not a separate test.
- Power note: with 200 calls, H3 can only detect |ρ| ≳ 0.2.

## The confound (stated in advance)
Good quarters make managers confident and push the stock up, so H1 and H3 mostly measure
"tone reflects the news". H2 is the real question. No free earnings-surprise data exists, so R0
stands in for "the news".

## Exploratory (labelled as such in all outputs)
- H1/H2 using hedge rates without the first prepared speaker (usually investor relations).
- Beta-adjusted R0 (beta from daily returns, trading days −250 to −11 before day 0).
- Prepared-vs-Q&A hedge gap vs R0.
- Mean R0 by AI guidance label.
- Anything by sector or per year.
