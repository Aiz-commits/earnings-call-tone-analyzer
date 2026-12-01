# Earnings Call Tone Analyzer — Design

Date: 2026-12-01 · Status: draft for approval · Portfolio project #2

## 1. Intent and why

A public portfolio project for a BBA student (Data Analytics & AI + FinTech) aiming at
finance/analytics internships and a US STEM MSc, who also sells freelance stock one-pagers.

It answers one question honestly: **"When managers sound nervous or confident on an earnings
call, does the stock move differently right after the call — and does tone tell us anything the
market's first reaction didn't already?"**

Two phases (student chose option C):
- **Phase A — the study (this design):** a measured, reproducible result published as GitHub
  repo + Streamlit Cloud app + LinkedIn post, like project 1
  (https://github.com/Aiz-commits/ai-forensic-red-flag-detector).
- **Phase B — money (later, own short design):** a "management tone" section in the freelance
  one-pagers (`<projects>\finance-reports\`, e.g. `nvda\build_report.py`) that
  quotes Phase A's real result. Only outlined in §9.

Success = a recruiter can understand the result in 1 minute, every number comes from this
project's own run, and the student can defend each choice in an interview. A null result
("tone adds nothing after the first reaction") is a valid, publishable outcome.

Origin: project #1 of an Instagram guide (@nishantaqc, "Earnings Call Sentiment Analyzer"). We
keep the idea and fix its weak points: AI doing math/counting, fake resume numbers
(e.g. "R² = 0.34" — never used), tiny sample, no pre-set rules.

## 2. Goals

1. Load the free transcript dataset once, clean it, and split each call into **prepared
   remarks** and **Q&A**, and each turn into **management** vs **other** (analyst/operator).
2. **Python layer, all usable calls (~25–30k):** hedge-word rate per 1,000 management words,
   separately for prepared remarks and for management answers in Q&A.
3. **AI layer, 200 random calls:** AI reads an anonymised transcript and gives a tone reading
   (confidence, guidance direction, Q&A defensiveness) with verbatim quotes that Python verifies.
4. **Market layer:** abnormal stock return around each call (stock minus SPY, free yfinance
   prices), with the reaction day set by the call time.
5. **Pre-registered tests** (rules frozen and committed before any return is looked at), an
   honest results table, a Streamlit app, a README, and a LinkedIn post draft.

## 3. Non-goals

- Trading signals, backtested strategies, or "predicts the stock" claims.
- Live analysis of new calls (Phase B / later "try your own" tab).
- Fine-tuning models, paid sentiment APIs, paid data (FactSet, Capital IQ, etc.).
- Earnings-surprise data (no reliable free history; see §7.6 for how we handle it).

## 4. Anti-goals (failure even if it "works")

- Any number not produced by this project's own run.
- The AI counting words or doing any math. AI only reads and labels; Python counts and computes.
- Anything that reads as investment advice. Wording: "tone signal", "relationship", never
  "predicts", "buy", "sell".
- Changing the tests, word list, windows or thresholds after seeing returns (no p-hacking).
  Any later extra analysis is labelled "exploratory".
- Republishing transcripts. The repo and app store only ids, scores, and short quotes
  (≤ 30 words each, max 3 per call).
- Letting the AI know which company/date it reads (look-ahead: it may remember the stock move).
- Leaking the student's email or real identity in git (use `Aiz-commits` + GitHub noreply).
- Paid tools or APIs.

## 5. Constraints

- Free only. Windows 11, `py -3`, project venv. ~3 GB free RAM typical → read the parquet in
  batches (pyarrow `iter_batches`), never all at once.
- AI reading runs through Claude Code subagents (model sonnet), pre-computed, results saved as
  JSON. ~14k tokens per call → ~3M tokens for 200 calls, spread over several sessions;
  the pipeline must resume where it stopped.
- Streamlit Cloud app must run from small committed result files only (no 1.8 GB parquet).
- Explanations and UI in simple English.

## 6. Data (recon done 2026-12-01)

**Transcripts:** Hugging Face `kurry/sp500_earnings_transcripts` (MIT label; one parquet
`parquet_files/part-0.parquet`, 1.8 GB; 33,362 calls, 685 companies, 2005–2025).
Fields: symbol, year, quarter (fiscal), date (`YYYY-MM-DD HH:MM:SS` call time), content,
structured_content [{speaker, text}], company_name, company_id.
- Random check of 240 calls: 231 end with a normal closing, median 53.8k characters. Broken
  rows exist but are rare (e.g. 11-character or speaker-list-only rows) → filtered (§7.1).
- Speakers have names but no roles → roles inferred (§7.1).
- Text likely originates from S&P Capital IQ; hence the no-republishing rule.

**Rejected:** `Rogersurf/earnings-call-transcripts` — "research and educational use only",
scraped from websites, unsafe for a public repo or paid reports.

**Prices:** yfinance daily adjusted closes for each ticker and SPY, cached to disk.

## 7. The design

### 7.1 Clean and split (Python)
- Study window: calls dated **2010-01-01 to 2024-12-31** (enough calls per year, full years).
- Keep a call if: content ≥ 20,000 characters; a Q&A start is found; ≥ 500 management words in
  prepared remarks and ≥ 300 in Q&A answers; one call per symbol+date (drop duplicates).
- **Q&A start** = first turn by a speaker named "Operator" (case-insensitive) whose text
  mentions "question", appearing after at least one non-operator turn. If none: first turn of
  a speaker who did not speak in the first part and whose text ends with "?" — else drop call.
- **Management** = non-operator speakers who speak before the Q&A start. In Q&A, their turns are
  "management answers"; everyone else (analysts) is excluded from counts. The first prepared
  speaker is usually investor relations — kept (it is still company voice); builder's call to
  log how often this matters. *(Claude's call)* Report the share of management words spoken by
  the first prepared speaker, and run an **exploratory** H1/H2 re-run that excludes that speaker.
- Duplicates *(Claude's call)*: when two rows share symbol+date, keep the longest `content`;
  ties → first in file order.
- Log every drop with a reason; the funnel (33,362 → … → final) goes in the README.

### 7.2 Hedge-word measure (Python, all usable calls)
- A fixed word list in `config/hedge_words.txt` (~40–60 entries, single words and short
  phrases), written **before** any returns are computed. Seed list: uncertain, uncertainty,
  headwind(s), softness, soft, challenging, cautious, caution, volatile, volatility, pressure(d),
  weak, weaker, weakness, difficult, slowdown, slower, decline(d), risk(s), unclear, may,
  might, could, possibly, perhaps, we believe, we think, hopefully, approximately, somewhat,
  depending on, too early to, hard to predict, visibility (as in "limited visibility").
  The builder finalises the list in one pass from general finance knowledge (not by looking at
  results) and commits it.
- Hedge rate = matches per 1,000 management words (whole-word, case-insensitive, phrases
  counted once, no double counting of a word inside a matched phrase).
- Computed separately for prepared remarks and Q&A answers, plus Q&A minus prepared
  ("does tone get shakier under questions?").
- **Not** the Loughran-McDonald dictionary (academic-only license; Phase B is commercial).

### 7.3 AI tone reading (200 calls)
- **Sample:** 200 calls drawn at random (seed 2026) from usable calls dated 2015–2024 **that
  have price data** (availability check only, §7.4 — no returns are computed yet). Fixed list
  saved to `data/ai_sample.csv` before any AI run.
- **Anonymise** before the AI sees text: replace company name, ticker and known name variants
  with "the Company"; speaker names with roles ("Executive 1", "Analyst 3", "Operator"); every
  4-digit year 1990–2030 and month-year dates with "[DATE]". Product names stay (limitation,
  stated in README).
- **Prompt** `prompts/tone_v1.md` (frozen before the first run). Output JSON per call:
  - `confidence` 1–10 (1 = very nervous, 10 = very confident) for prepared remarks and for Q&A;
  - `guidance_direction`: raised / maintained / lowered / withdrawn / none_given / unclear;
  - `qa_defensiveness` 1–10 (dodging, refusing, deflecting, repeated non-answers);
  - up to 3 `evidence` items {quote, what_it_shows}; quotes must be verbatim ≤ 30 words;
  - short plain-English `summary` (≤ 60 words).
  The prompt forbids counting, percentages, and guessing the company.
- **Verification** (reuse project 1's `ai_check.py` pattern): Python normalises text and drops
  any quote not found word-for-word in the anonymised transcript; scores are clamped; labels
  outside the allowed set become "unclear"; drops are logged. *(Claude's call)* Results JSON,
  repo and app store and show the **anonymised** quotes ("the Company", "Executive 1") — the
  check stays exact, and the public files carry even less original text.
- **Leak check:** a separate pass on 20 of the 200 anonymised calls asks only "which company and
  year is this?"; the hit rate is reported in the README.
- **Consistency check:** 20 calls are read twice (fresh subagents); score agreement is reported.
- Runs in batches (≈5 calls per sonnet subagent), saves one JSON per call, skips calls already
  done → resumable across sessions.

### 7.4 Market reaction (Python)
- Call times are assumed US Eastern; builder verifies with 10 well-known calls (e.g. Apple
  after-close calls) before freezing rules, and counts calls with a missing or 00:00 time.
- **Day 0:** call before 09:30 → the call date; call 09:30–16:00 → the call date; call after
  16:00 → next trading day. Non-trading call dates → next trading day. All "days" are
  **trading days** (from SPY's price calendar).
- **Fallback *(Claude's call)*:** a call with a missing/00:00 time uses a 2-day window
  (close day −1 → close day +1, with day 0 = call date) and is flagged. If the 10-call check
  fails or > 20% of calls lack a usable time, **every** call uses that 2-day window and R_drift
  starts at close of day +2. This choice is made and written into the pre-registration before
  any return is computed.
- **Reaction return (R0)** = stock return from close of the trading day before day 0 to close of
  day 0, minus SPY's return over the same span. Simple excess return, no beta — intentional,
  easy to explain; a market-model (beta-adjusted) version is **exploratory** only. Prices are
  yfinance auto-adjusted closes (splits + dividends) for both stock and SPY.
- **Drift return (R_drift)** = stock minus SPY, close of day 1 to close of day 20 (trading
  days; starting at day 1 leaves a one-day buffer against time-stamp errors). Quarterly calls
  are ~63 trading days apart, so windows of the same company do not overlap; company-clustered
  SEs cover the remaining dependence.
- Tickers that yfinance can't price (renamed/delisted) are dropped and counted in the funnel.
  Price **availability** is checked right after cleaning (before the AI sample is drawn);
  returns are computed only after the pre-registration commit.

### 7.5 Pre-registered tests (frozen in `config/preregistration.md`, committed before step 7.4 runs)
| # | Question | Measure | Test |
|---|---|---|---|
| H1 | Do calls with more hedging get a worse first reaction? | Q&A hedge rate vs R0 (all calls) | Spearman ρ; top-vs-bottom quintile mean R0 difference with bootstrap 95% CI |
| H2 | Does hedging tell us anything **after** the first reaction? | Q&A hedge rate vs R_drift, controlling for R0 | OLS: R_drift ~ hedge_z + R0 + year dummies, SEs clustered by company |
| H3 | Does the AI's confidence line up with the first reaction? | AI Q&A confidence vs R0 (200 calls) | Spearman ρ, bootstrap 95% CI |
| H4 | Do the AI and the word count agree? (sanity) | AI confidence vs hedge rate (200 calls) | Spearman ρ (expect negative) |

- **One primary statistic per hypothesis *(Claude's call)*:** H1 = Spearman ρ (p-value);
  H2 = the `hedge_z` coefficient's clustered t-test; H3 = Spearman ρ. The H1 quintile spread is
  descriptive (headline chart), not a separate test.
- Significance: α = 0.05 with Bonferroni across H1–H3 (p < 0.0167). H4 is a sanity check.
- Hedge rates are standardised **within year** (z-score per year) to remove drifts in how calls
  are written over time.
- Honest power note: with 200 calls the AI tests can only detect |ρ| ≳ 0.2; stated in README.
- Everything else (sectors, prepared-vs-Q&A gap, guidance direction vs R0, per-year plots) is
  labelled **exploratory**.

### 7.6 The obvious confound (stated, not hidden)
Good quarters make managers confident *and* push the stock up, so H1/H3 mostly measure "tone
reflects the news". H2 is the real question — does tone add anything once the market has
reacted? We have no free surprise data, so R0 stands in for "the news". README says this
plainly.

### 7.7 Outputs
- `results/call_measures.parquet` (ids, dates, hedge rates, R0, R_drift — no text),
  `results/ai/*.json` (verified AI readings), `results/tests.json` (H1–H4 numbers),
  `results/funnel.json`. These are committed (a few MB); the parquet download and price cache
  stay git-ignored.
- **Streamlit app** (reuse project 1's layout + validated dataviz palette, `#2a78d6` /
  `#eb6834`): Home (1-minute answer + headline chart: R0 by hedge quintile with CIs), "Read a
  call" (one of the 200: scores, guidance, verified quotes, summary, its R0), Method (funnel,
  word list, rules, limitations, leak/consistency checks).
- README: question, data, method, results table, limitations, "how to rerun".
- LinkedIn post draft (FR first then EN, like project 1) — posted only after the student
  approves, on the profile "Ilyass Aizzi" (check the name first).

### 7.8 Project layout
`<projects>\earnings-call-analyzer\` — `src/tone/` (load, split, hedge, anonymise,
ai_check, prices, tests), `scripts/` (numbered pipeline steps), `prompts/`, `config/`,
`data/` (raw + cache, git-ignored), `results/`, `app/`, `tests/` (pytest, TDD on every
Python function). Git identity per repo: `Aiz-commits` + GitHub noreply email.

## 8. Approaches considered

| | How | Trade-off |
|---|---|---|
| A. Reel-sized | AI reads 40 calls (10 firms × 4 quarters) | Cheap, but any result is mostly luck; weak portfolio claim |
| **B. Two layers (chosen)** | Python hedge count on ~all calls + AI on 200 random calls | Big honest test for free; AI part big enough to say something; ~3M tokens |
| C. AI-heavy | AI reads 500+ calls | Stronger AI result, but days of usage; little gain over B since Python covers scale |

Student asked for "the best option" → B (Claude's pick).
Transcript source: kurry (MIT, complete enough) over Rogersurf (research-only license).
AI layer: pre-computed by Claude Code subagents (as in project 1), not a live API.

## 9. Phase B outline (separate short design later)
Add a "Management tone" box to the one-pager: hedge rate of the latest call vs the company's own
history and vs the study's distribution, 2–3 verified quotes, and one sentence quoting Phase A's
real result (e.g. "In our 25,000-call study, hedging related to X"). **Open risk:** the dataset
ends mid-2025, so new calls need a free, legal transcript source (company IR pages / user-supplied
text) — to be settled in the Phase B design.

## 10. Left to the builder
- Final hedge word list (one pass, before returns, committed).
- Exact anonymisation regexes and name-variant list.
- Batch sizes, caching layout, file names, chart styling details within the palette.
- How to log the investor-relations-speaker effect (§7.1).
