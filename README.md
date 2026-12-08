# Earnings Call Tone → Stock Moves

**Does the way managers talk on earnings calls line up with how the stock moves afterwards?**
A pre-registered study of S&P 500 earnings calls, 2010–2024. Research and education only — not investment advice.

**Live app:** https://earnings-call-tone.streamlit.app

## The answer in one minute

| # | Question (rules fixed before any return was computed) | Result | Passes (p < 0.0167)? |
|---|---|---|---|
| H1 | More hedging in management's Q&A answers ↔ worse reaction day? | Spearman ρ = −0.032 (95% CI −0.045 to −0.019), p ≈ 2×10⁻⁶, n = 22,974 | **yes** |
| H2 | Does hedging relate to the next 20 trading days, after the reaction day? | +0.096 pp per standard deviation, p = 0.027, 567 companies | **no** |
| H3 | Does an AI's "confidence" score line up with the reaction day? | ρ = +0.181 (95% CI 0.026 to 0.323), p = 0.010, n = 200 | yes — **but see the leak check** |
| H4 | Sanity: does the AI score agree with the word count? | ρ = −0.067, p = 0.34, n = 200 | (reported only) |

- **A small link on the day, no reliable link after.** Calls in the most-hedging fifth did 0.55 percentage points
  worse than the least-hedging fifth on the reaction day (bootstrap 95% range −0.76 to −0.33). A typical
  earnings-day move is about ±5%, so this is real but small. Over the following 20 trading days the estimate is
  +0.10 pp per standard deviation of hedging (p = 0.027) — it does not pass the pre-registered threshold (0.0167),
  so we report no reliable drift effect. This is an association, not a trading signal.
- **"Blind" AI reading is not blind.** With company names, tickers, people, dates and websites removed, an AI still
  named the right company in **19 of 20** test calls and the right year in **18 of 20**, from business context alone.
  So the H3 result may partly reflect what the model *remembers* about these stocks. H1 and H2 use only Python word
  counts and are not affected.
- The AI score and the word count barely agree (H4) — they measure different things.

## Data

- **Transcripts:** Hugging Face [`kurry/sp500_earnings_transcripts`](https://huggingface.co/datasets/kurry/sp500_earnings_transcripts)
  (MIT label). The text likely originates from a commercial provider, so **this repo never republishes transcripts** —
  only text-free measures, scores and short (≤ 30-word) anonymised quotes.
- **Prices:** free Yahoo Finance daily closes (yfinance, adjusted), stock minus the S&P 500 ETF (SPY).

| Step | Calls |
|---|---|
| In the dataset | 33,362 |
| Outside 2010–2024 | −5,066 |
| Too few management words in prepared remarks / Q&A | −1,589 / −541 |
| Too short / no Q&A found | −209 / −108 |
| Duplicates | −2 |
| **Usable** | **25,847** |
| With prices on the reaction day (81 delisted tickers could not be priced) | **22,974** |

## Method

1. **Split each call** into prepared remarks and Q&A; management = people who speak before the Q&A starts.
   Older transcripts (≈2014–2018) had header turns and broken speaker labels — repaired before measuring.
2. **Hedge-word rate (Python, all calls):** matches of a fixed 59-term list (`config/hedge_words.txt` — "uncertain",
   "headwinds", "too early to", "we believe", …) per 1,000 management words. The legal "forward-looking statements"
   sentences are removed first, and the month "May" is not counted. The list was frozen before any return existed.
3. **AI reading (200 random calls, seed 2026):** an AI (Claude Sonnet, via Claude Code) read each anonymised call and
   scored confidence, guidance direction and Q&A defensiveness. It never counted or calculated. Python dropped any
   quote not found word-for-word in the text (12 quotes in 11 calls dropped; quotes must be 4–30 words). Rejected quotes are stored only as an 8-word preview.
4. **Reaction day:** call before 16:00 ET → that day; after the close → next trading day. Unclear call times (2.1%)
   use a 2-day window. Checked on 10 well-known calls (10/10 correct).
5. **Pre-registration:** `config/preregistration.md` was committed before any return was computed — check the git
   history. One primary statistic per question; Bonferroni threshold p < 0.0167.

## Checks and honest limits

- **Leak check:** 19/20 companies and 18/20 years identified by a (smaller) AI model despite anonymisation.
- **Consistency check:** 20 calls read twice by fresh AI readers — Q&A confidence scores agree closely
  (Spearman ρ = 0.92, average gap 0.3 points on a 1–10 scale), same guidance label 18 of 20 times.
- **The obvious confound:** good quarters make managers confident *and* lift the stock, so H1/H3 mostly say "tone
  reflects the news". No free earnings-surprise data exists, so the reaction day stands in for "the news"; the real
  question is H2 — and there the link does not pass the pre-registered threshold.
- **Boilerplate filter:** sentences mentioning "forward-looking", "safe harbor", "risk factors", "Securities Act",
  "Form 10-K", "10-Q" or "non-GAAP" are removed before counting — this also removes some factual sentences.
- **Within-year standardisation** uses all calls of the same year, which is fine for an association study but would be
  look-ahead if read as a trading signal.
- **Timeline in git:** prices were downloaded and cached (commit `3b05148`) before the pre-registration commit
  (`45fe0ba`), but no return was computed until after it (`dc2e6ad`).
- **Survivorship:** mostly large US companies still listed today.
- **Role labels:** a CEO who speaks only in the Q&A is treated as an analyst (e.g. one JPMorgan call).
- **A bug we found and fixed:** speaker labels like `''`, `A` or `.` garbled 8 of the 200 AI inputs; fixed with a
  test, and those 8 calls were re-read from clean text.
- **Exploratory (not pre-registered):** H1 holds without the first speaker (ρ = −0.032) and with a beta-adjusted
  return (ρ = −0.032); calls where the AI saw guidance *lowered* had a mean reaction of −4.2% (n = 16) vs +1.2% for
  *raised* (n = 51).

## Run it yourself

```bash
py -3 -m venv .venv && .venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python scripts/00_download.py          # 1.8 GB parquet
set PYTHONPATH=src
.venv/Scripts/python scripts/01_build_measures.py    # ~20 min
.venv/Scripts/python scripts/02_prices.py
.venv/Scripts/python scripts/03_draw_sample.py
.venv/Scripts/python scripts/04_prepare_ai_inputs.py # then AI readings with prompts/tone_v1.md
.venv/Scripts/python scripts/05_validate_ai.py
.venv/Scripts/python scripts/06_ai_checks.py
.venv/Scripts/python scripts/07_returns_and_tests.py
.venv/Scripts/python -m streamlit run app/Home.py
.venv/Scripts/python -m pytest -q
```

Built by a BBA student (Data Analytics & AI + FinTech) as portfolio project #2, after
[AI Forensic Red-Flag Detector](https://github.com/Aiz-commits/ai-forensic-red-flag-detector).
