# Earnings Call Tone Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Measure management tone on S&P 500 earnings calls (Python hedge-word rate on ~25k calls + blind AI reading of 200 calls) and test, with pre-registered rules, whether tone relates to the stock's reaction and 20-day drift; publish as repo + Streamlit app.

**Architecture:** A numbered script pipeline (`scripts/00…07`) over small tested modules in `src/tone/`. The 1.8 GB parquet is streamed in batches; only text-free measures and verified AI readings are committed to `results/`. The AI step is done by Claude Code sonnet subagents reading anonymised text files; Python validates their JSON.

**Tech Stack:** Python 3.14 (`py -3`, `.venv`), pandas, pyarrow, requests, yfinance, scipy, statsmodels, streamlit, plotly, pytest.

**Spec:** `docs/superpowers/specs/2026-12-01-earnings-call-analyzer-design.md`

## Global Constraints

- Free only; no paid APIs or data. AI = Claude Code subagents (model sonnet), pre-computed.
- AI never counts or computes; all numbers come from Python in this repo.
- Never commit transcript text: `data/raw/`, `data/cache/`, `data/ai_inputs/` are git-ignored. Published quotes ≤ 30 words, max 3 per call, anonymised.
- Study window: calls dated 2010-01-01 to 2024-12-31. AI sample: 200 calls, seed 2026, from usable + priced calls dated 2015–2024.
- `config/hedge_words.txt` and `config/preregistration.md` are committed **before** any return is computed (Task 6 commit precedes Task 10).
- Wording: "tone signal", "relationship"; never "predicts", "buy", "sell", never investment advice.
- Git identity (repo-local): `Aiz-commits` / `312724055+Aiz-commits@users.noreply.github.com`. Never push or publish without the student's OK.
- Read the parquet with `pyarrow.parquet.ParquetFile.iter_batches(batch_size=500)`; never load it whole (~3 GB free RAM).
- Run everything with `.venv/Scripts/python` (Windows).
- Call id format everywhere: `f"{symbol}_{date[:10]}"` (e.g. `AAPL_2020-07-30`).

## Review Focus

1. **Safe-harbor boilerplate** ("forward-looking statements … may … risks … uncertainties") in the IR opener would inflate prepared-remarks hedge rates → sentences containing `forward-looking`, `safe harbor`, `risk factors`, `Securities Act`, `Form 10-K`, `10-Q`, `non-GAAP` are removed before counting (Task 3 test).
2. **"May" the month** must not count as a hedge → `may` matches only in lowercase (case-sensitive) (Task 3 test).
3. **Tickers that are ordinary words** (`A`, `ALL`, `KEY`, `ON`, `IT`) must not be replaced inside normal text → ticker replaced only as an uppercase whole word of length ≥ 2, or in the form `NYSE: X` / `NASDAQ: X` (Task 7 test).
4. **Call on a weekend/holiday or with time 00:00** → next trading day / 2-day fallback, never a crash or a silent wrong day (Task 5 tests).
5. **Malformed AI output** (missing keys, non-JSON, curly quotes, quotes over 30 words) → validator raises on missing core scores, drops bad quotes, the batch script logs and continues (Task 8 tests).

---

### Task 1: Scaffold + streaming loader

**Files:**
- Create: `requirements.txt`, `pytest.ini`, `.gitignore`, `src/tone/__init__.py`, `src/tone/load.py`, `scripts/00_download.py`, `tests/conftest.py`, `tests/test_load.py`

**Interfaces:**
- Produces: `iter_calls(path: Path, batch_size: int = 500) -> Iterator[dict]` yielding `{"row_index": int, "symbol": str, "company_name": str, "date": str, "content": str, "turns": list[dict]}` (each turn `{"speaker": str, "text": str}`); `call_id(symbol: str, date: str) -> str`.
- Produces: fixture `tiny_parquet(tmp_path) -> Path` writing a 3-row parquet with the dataset's schema (one clean call, one 11-char call, one duplicate of the clean call that is shorter).

- [ ] **Step 1:** `git init`; repo-local identity (Global Constraints); `.gitignore` = `.venv/ data/raw/ data/cache/ data/ai_inputs/ __pycache__/ .pytest_cache/ .env .superpowers/`; `py -3 -m venv .venv`; install pandas, pyarrow, requests, yfinance, scipy, statsmodels, streamlit, plotly, pytest; pin resolved versions in `requirements.txt`; `pytest.ini` with `pythonpath = src`.
- [ ] **Step 2: Failing tests:** `test_iter_calls_yields_all_rows` (3 rows, row_index 0..2, turns are dicts with `speaker`/`text`); `test_call_id` (`call_id("AAPL", "2020-07-30 17:00:00") == "AAPL_2020-07-30"`).
- [ ] **Step 3:** Run `.venv/Scripts/python -m pytest tests/test_load.py -v` → FAIL (import error).
- [ ] **Step 4:** Implement `load.py` with `pq.ParquetFile(path).iter_batches(batch_size, columns=[...])`. `scripts/00_download.py` streams `https://huggingface.co/datasets/kurry/sp500_earnings_transcripts/resolve/main/parquet_files/part-0.parquet` to `data/raw/part-0.parquet` with `requests` (skip if the file exists with size 1,824,805,388 bytes).
- [ ] **Step 5:** Tests PASS. Run the download in the background; check final size.
- [ ] **Step 6:** Commit `feat: scaffold and streaming transcript loader`.

### Task 2: Split calls and clean filter

**Files:**
- Create: `src/tone/split.py`, `src/tone/clean.py`, `tests/test_split.py`, `tests/test_clean.py`

**Interfaces:**
- Consumes: a row dict from `iter_calls`.
- Produces: `@dataclass SplitCall(prepared_mgmt: list[tuple[str, str]], qa_mgmt: list[tuple[str, str]], mgmt_speakers: list[str], first_speaker: str, qa_start: int)` — lists of `(speaker, text)`; `split_call(turns: list[dict]) -> SplitCall | None`.
- Produces: `word_count(texts: list[str]) -> int` (regex `[A-Za-z']+`); `drop_reason(row: dict, split: SplitCall | None) -> str | None` returning `"out_of_window"`, `"too_short"`, `"no_qa"`, `"few_prepared_words"`, `"few_qa_words"` or `None`; `dedupe(rows: list[dict]) -> list[dict]` (per call_id keep longest content, ties → lowest row_index).

- [ ] **Step 1: Failing tests:** `test_qa_start_is_operator_question_turn` (Operator intro, CEO, CFO, Operator "we will now begin the question-and-answer session", Analyst, CEO → qa_start == 3, mgmt_speakers == ["CEO", "CFO"], qa_mgmt == [("CEO", answer)]); `test_operator_case_insensitive`; `test_fallback_question_mark` (no operator; new speaker whose text ends "?" starts Q&A); `test_no_qa_returns_none`; `test_analyst_text_excluded`; `test_drop_reasons` (2009-12-31 → out_of_window; 19,999 chars → too_short; 499 prepared mgmt words → few_prepared_words; 299 Q&A mgmt words → few_qa_words); `test_dedupe_keeps_longest`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement per spec §7.1 (thresholds 20,000 chars, 500 / 300 management words, window 2010-01-01…2024-12-31).
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `feat: split calls into prepared/Q&A and filter`.

### Task 3: Hedge-word measure

**Files:**
- Create: `config/hedge_words.txt`, `src/tone/hedge.py`, `tests/test_hedge.py`

**Interfaces:**
- Produces: `load_hedge_list(path: Path) -> list[str]` (expands `x(s)` / `x(d)` forms); `strip_boilerplate(text: str) -> str`; `count_hedges(text: str, terms: list[str]) -> int`; `hedge_rate(texts: list[str], terms: list[str]) -> tuple[float, int]` = (hits per 1,000 words, word count) after `strip_boilerplate`; empty → `(0.0, 0)`.

- [ ] **Step 1:** Write `config/hedge_words.txt` in ONE pass from the spec's seed list plus general finance knowledge (40–60 lines, one term per line, phrases allowed, `#` comments). Do not look at any data while writing it.
- [ ] **Step 2: Failing tests:** `test_phrase_counted_once_not_its_words` ("we think" = 1 hit); `test_whole_word_only` ("mayor" ≠ "may", "risky" ≠ "risk" unless listed); `test_may_month_not_counted` ("In May we launched" → 0; "we may see" → 1; "Uncertain" → 1); `test_plural_variants` ("headwinds" counts from `headwind(s)`); `test_boilerplate_removed` (a sentence with "forward-looking statements … may … risks" adds 0); `test_rate_per_1000` (2 hits in 400 words → 5.0).
- [ ] **Step 3:** Run → FAIL.
- [ ] **Step 4:** Implement: one regex alternation, longest terms first, `\b` boundaries, `re.IGNORECASE`, plus a separate case-sensitive `\bmay\b`; sentences split on `(?<=[.!?])\s+`; boilerplate markers from Review Focus #1.
- [ ] **Step 5:** Run → PASS.
- [ ] **Step 6:** Commit `feat: hedge word list and rate` (list now frozen; any later change is logged as exploratory).

### Task 4: Build the measures table (all calls)

**Files:**
- Create: `src/tone/measures.py`, `scripts/01_build_measures.py`, `tests/test_measures.py`

**Interfaces:**
- Consumes: Tasks 1–3.
- Produces: `measure_call(row: dict, split: SplitCall, terms: list[str]) -> dict` with keys `call_id, row_index, symbol, company_name, call_dt, year, words_prep, words_qa, hedge_prep, hedge_qa, hedge_gap (qa − prep), first_speaker_share (first speaker's words / words_prep), hedge_prep_no_first, hedge_qa_no_first` (the last two exclude the first prepared speaker's turns).
- Produces files: `results/call_measures.parquet` (those columns, no text); `results/funnel.json` = `{"total": n, "dropped": {reason: n}, "duplicates": n, "kept": n}`.

- [ ] **Step 1: Failing tests:** `test_measure_call_columns_and_values` (exact key set; hedge_gap == hedge_qa − hedge_prep; no value is a string longer than 100 chars); `test_no_first_differs_when_first_speaker_hedges`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** Run `scripts/01_build_measures.py` on the real parquet (background). Expected: `funnel.json` total 33,362, kept roughly 20–30k; print drop counts.
- [ ] **Step 6:** Commit `feat: measures table for all usable calls` (with the two results files).

### Task 5: Prices, day 0, time-stamp check

**Files:**
- Create: `src/tone/prices.py`, `scripts/02_prices.py`, `tests/test_prices.py`

**Interfaces:**
- Produces: `yf_symbol(symbol: str) -> str` (`.` → `-`); `get_prices(symbol: str, cache_dir: Path) -> pd.Series` (auto-adjusted closes 2009-12-01…2025-03-31, cached CSV in `data/cache/`; empty Series if unavailable); `day0(call_dt: str, calendar: pd.DatetimeIndex) -> tuple[pd.Timestamp, bool]` = (day 0, time_known); `shift(day: pd.Timestamp, n: int, calendar) -> pd.Timestamp`; `excess_return(stock: pd.Series, spy: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> float | None`.
- Produces file: `results/price_coverage.json` = `{"priced_calls": n, "unpriced_symbols": [...], "time_missing_share": x, "time_check": [{"call_id", "call_dt", "expected_session", "ok"}]}`.

- [ ] **Step 1: Failing tests:** `test_before_open_is_same_day` (08:00 Tuesday); `test_during_session_is_same_day` (11:00); `test_after_close_is_next_trading_day` (16:30 Friday → Monday); `test_weekend_call_moves_forward`; `test_holiday_moves_forward` (date absent from calendar); `test_midnight_time_unknown` (`"… 00:00:00"` → time_known False, day 0 = call date or next trading day); `test_excess_return` (stock 100→110, SPY 100→105 → 0.05); `test_excess_return_missing_price_none`; `test_yf_symbol` (`"BRK.B"` → `"BRK-B"`).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (calendar = SPY's trading dates). **Step 4:** Run → PASS.
- [ ] **Step 5:** Run `scripts/02_prices.py`: fetch SPY + every kept symbol (cache; 0.5 s pause between symbols); record priced symbols, share of calls with time 00:00/missing, and check 10 known calls (AAPL, MSFT, AMZN, GOOGL, META after-close; JPM, WMT, JNJ, PG, KO before-open; one call each, 2018–2023) — `ok` if the dataset time falls in that session. **No returns are computed in this task.**
- [ ] **Step 6:** Commit `feat: prices cache, day-0 rule, time check`.

### Task 6: Freeze rules + draw AI sample

**Files:**
- Create: `config/preregistration.md`, `scripts/03_draw_sample.py`, `data/ai_sample.csv`

**Interfaces:**
- Consumes: `results/call_measures.parquet`, `results/price_coverage.json`.
- Produces: `data/ai_sample.csv` with columns `call_id, row_index, symbol, company_name, call_dt, leak_check, consistency_check` (200 rows; two disjoint 20-row boolean flags).

- [ ] **Step 1:** Write `preregistration.md`: copy spec §7.4–7.6, then the **window decision** from Task 5's numbers: all 10 checks ok and time_missing_share ≤ 0.20 → `WINDOW_MODE = "session"` (with per-call 2-day fallback); else `WINDOW_MODE = "two_day"` (every call close −1 → close +1, R_drift from close +2 to +20). Name the primary statistic per hypothesis (H1 Spearman ρ; H2 clustered t on `hedge_z`; H3 Spearman ρ; Bonferroni p < 0.0167; H4 sanity). Record the git hash of `config/hedge_words.txt`.
- [ ] **Step 2:** `03_draw_sample.py`: kept + priced + 2015-01-01 ≤ call_dt ≤ 2024-12-31 → `sample(n=200, random_state=2026)`; shuffle with `random_state=2027`: first 20 → `leak_check`, next 20 → `consistency_check`.
- [ ] **Step 3:** Run it; verify 200 unique call_ids and 20 + 20 flags.
- [ ] **Step 4:** Commit `chore: pre-registration and AI sample (frozen before returns)`. This commit must exist before Task 10 runs.

### Task 7: Anonymiser + AI input files

**Files:**
- Create: `src/tone/anonymise.py`, `scripts/04_prepare_ai_inputs.py`, `tests/test_anonymise.py`

**Interfaces:**
- Consumes: `split_call`, `iter_calls`, `data/ai_sample.csv`.
- Produces: `name_variants(company_name: str) -> list[str]` (full name; without suffixes Inc./Inc/Corp./Corporation/Company/Co./Ltd./plc/Holdings/Group and leading "The "; first word if ≥ 4 letters); `anonymise(turns: list[dict], split: SplitCall, company_name: str, symbol: str) -> str` returning lines `"<Role>: <text>"` with roles `Operator`, `Executive N` (order of first appearance in mgmt_speakers), `Analyst N`, and a line `--- Q&A ---` before turn qa_start.
- Produces files: `data/ai_inputs/<call_id>.txt` (git-ignored).

- [ ] **Step 1: Failing tests:** `test_company_names_replaced` ("Apple Inc." and "Apple" → "the Company"); `test_ticker_word_safe` (symbol `A`: "a strong quarter" unchanged; symbol `KEY`: "a key driver" unchanged, "NYSE: KEY" → "NYSE: [TICKER]"); `test_speaker_names_replaced_everywhere` (exec full name and first name inside an analyst's text → "Executive 1"); `test_years_and_month_dates_masked` ("fiscal 2021", "March 2020" → "fiscal [DATE]", "[DATE]"); `test_qa_marker_present`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** Run `04_prepare_ai_inputs.py` (one streaming pass over the 200 row_indexes). Python check over all 200 files: none contains its company name variants, ticker (as defined above) or a 4-digit year 1990–2030.
- [ ] **Step 6:** Commit `feat: anonymiser and AI input builder`.

### Task 8: Tone prompt + validator

**Files:**
- Create: `prompts/tone_v1.md`, `prompts/leak_v1.md`, `src/tone/ai_check.py`, `scripts/05_validate_ai.py`, `tests/test_ai_check.py`

**Interfaces:**
- Produces: `validate_tone(raw: dict, text: str) -> tuple[dict, list[str]]` → clean `{confidence_prepared: int, confidence_qa: int, guidance_direction: str, qa_defensiveness: int, evidence: [{quote, what_it_shows}], summary: str, dropped: [str]}` + log; raises `ValueError` if `confidence_qa` or `confidence_prepared` missing.
- Produces files: `results/ai_raw/<call_id>.json` (agent output), `results/ai/<call_id>.json` (validated), `results/ai_validation_log.json`.

- [ ] **Step 1:** `prompts/tone_v1.md`: role (one anonymised earnings call), the JSON schema above, anchors for 1 / 5 / 10 on each scale, guidance labels `raised|maintained|lowered|withdrawn|none_given|unclear`, rules: quotes copied exactly, ≤ 30 words, max 3; no counting, computing or percentages; do not guess or name the company; output JSON only. `prompts/leak_v1.md`: name the company and the year of this call or say unknown; JSON `{company, year, confidence_1_10}`.
- [ ] **Step 2: Failing tests** (port project 1's `normalise` from `forensic-detector/src/forensic/ai_check.py`): `test_quote_must_exist`; `test_curly_quotes_match`; `test_quote_over_30_words_dropped`; `test_max_three_evidence`; `test_scores_clamped` (0 → 1, 14 → 10); `test_bad_guidance_label_becomes_unclear`; `test_missing_confidence_raises`; `test_summary_truncated_to_60_words`.
- [ ] **Step 3:** Run → FAIL. **Step 4:** Implement. **Step 5:** Run → PASS.
- [ ] **Step 6:** `05_validate_ai.py`: each `results/ai_raw/*.json` validated against `data/ai_inputs/<id>.txt` → `results/ai/`; non-JSON or ValueError → logged, skipped, run continues.
- [ ] **Step 7:** Commit `feat: tone prompt and AI output validator`.

### Task 9: Run the AI readings (operational, resumable)

**Files:**
- Create: `scripts/06_ai_checks.py`, `results/ai_raw/`, `results/ai/`, `results/ai_leak/`, `results/ai_repeat/`, `results/ai_checks.json`

- [ ] **Step 1:** List sample call_ids with no `results/ai_raw/` file. Per batch of 5, dispatch one Agent (`model: sonnet`) with the text of `prompts/tone_v1.md`, the 5 paths in `data/ai_inputs/`, and the instruction to Write one JSON per call to `results/ai_raw/<call_id>.json`. Up to 3 batches in parallel. Stop when usage is tight; the next session resumes from the missing list.
- [ ] **Step 2:** After each round run `05_validate_ai.py`; re-queue calls that failed (1 retry, then recorded as failed).
- [ ] **Step 3:** Leak check: the 20 `leak_check` calls with fresh sonnet agents and `prompts/leak_v1.md` → `results/ai_leak/`. Consistency: the 20 `consistency_check` calls re-read with `tone_v1.md` by fresh agents → `results/ai_repeat/` (validated like the main run).
- [ ] **Step 4:** `scripts/06_ai_checks.py` → `results/ai_checks.json`: leak hit rate (Python matches the guessed company against `name_variants`), consistency = Spearman of first vs repeat `confidence_qa` + share of identical guidance labels, failed-call count.
- [ ] **Step 5:** Commit `data: AI tone readings (validated)`.

### Task 10: Returns + pre-registered tests

**Files:**
- Create: `src/tone/stats.py`, `scripts/07_returns_and_tests.py`, `tests/test_stats.py`

**Interfaces:**
- Consumes: Task 5 functions; `WINDOW_MODE` constant at the top of the script copied from `config/preregistration.md`; `results/call_measures.parquet`; `results/ai/`.
- Produces: `zscore_within_year(df: pd.DataFrame, col: str) -> pd.Series`; `spearman_ci(x, y, n_boot: int = 2000, seed: int = 2026) -> dict` (`rho, p, ci_low, ci_high, n`); `quintile_spread(x, y, n_boot: int = 2000, seed: int = 2026) -> dict` (`means: list[float]` per quintile, `diff` = Q5 − Q1, `ci_low, ci_high`); `h2_ols(df: pd.DataFrame) -> dict` (`coef, se, t, p, n, n_firms`; statsmodels `r_drift ~ hedge_qa_z + r0 + C(year)`, cluster by symbol).
- Produces files: `results/call_measures.parquet` gains `r0, r_drift, time_known, hedge_qa_z`; `results/tests.json` = `{"H1": {...,"pass"}, "H2": {...}, "H3": {...}, "H4": {...}, "quintiles": {...}, "exploratory": {"no_first_speaker": {H1, H2}, "beta_adjusted_h1": {...}, "gap_vs_r0": {...}, "guidance_mean_r0": {label: mean}}}`, `pass` = p < 0.0167 for H1–H3.

- [ ] **Step 1: Failing tests:** `test_zscore_within_year` (each year mean 0, sd 1); `test_spearman_perfect` (rho 1.0); `test_quintile_spread_sign` (y = −x → diff < 0); `test_h2_recovers_coef` (simulated 500 rows, 50 firms, true coef −0.002 → |coef + 0.002| < 0.001); `test_bootstrap_deterministic` (same seed → same CI).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** Check `git log --oneline -- config/preregistration.md` shows the Task 6 commit; then run `07_returns_and_tests.py` (beta for the exploratory version: OLS of daily stock on SPY returns over trading days −250…−11 before day 0). Print the results table.
- [ ] **Step 6:** Commit `results: returns and pre-registered tests`.

### Task 11: Streamlit app

**Files:**
- Create: `app/Home.py`, `app/data.py`, `app/pages/1_Read_a_call.py`, `app/pages/2_Method.py`, `.streamlit/config.toml`, `tests/test_app_data.py`
- Modify: `<workspace>\.claude\launch.json` (add entry `earnings-call-analyzer`, port 8511)

**Interfaces:**
- Consumes: only `results/*` and `config/hedge_words.txt`.
- Produces: `app/data.py` loaders (`st.cache_data`): `load_measures() -> pd.DataFrame`, `load_tests() -> dict`, `list_ai_calls() -> list[str]`, `load_ai(call_id: str) -> dict`, `load_funnel() -> dict`, `load_ai_checks() -> dict`.

- [ ] **Step 1: Failing test** `test_app_loaders_read_results` (all loaders return non-empty objects; no column named content/text/transcript).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement loaders. **Step 4:** Run → PASS.
- [ ] **Step 5:** Load the `dataviz` skill, then build pages (palette `#2a78d6` / `#eb6834`, background `#fcfcfb`, as project 1): **Home** = one-sentence answer whose wording Python picks from H1/H2 pass/fail + bar chart of mean R0 per hedge quintile with CI + H1–H4 table + "research only, not investment advice"; **Read a call** = picker over the 200 (symbol + date shown; the AI read them blind), scores, guidance, verified quotes, summary, R0 and R_drift; **Method** = funnel, word list, rules, leak + consistency results, limitations (confound §7.6, power note, product names not masked).
- [ ] **Step 6:** preview_start `earnings-call-analyzer`; every page renders, no console errors; screenshot Home.
- [ ] **Step 7:** Commit `feat: Streamlit app`.

### Task 12: README, LinkedIn draft, final review

**Files:**
- Create: `README.md`, `docs/linkedin_post.md`

- [ ] **Step 1:** README: question, 1-minute answer (numbers from `tests.json`), data + license note (kurry MIT label; transcripts not republished), funnel, method, results table, limitations, how to rerun (`00` → `07`), disclaimer. Every number must appear in a `results/` file.
- [ ] **Step 2:** `docs/linkedin_post.md`: FR first, then EN, professional, no hype, placeholders for repo + app links.
- [ ] **Step 3:** `.venv/Scripts/python -m pytest -q` → all pass.
- [ ] **Step 4:** Final review by a fresh opus agent over the whole repo vs the spec (pre-registration order in git log, no transcript text in `results/`, README numbers match `tests.json`). Fix findings.
- [ ] **Step 5:** Commit `docs: README and LinkedIn draft`. **Stop** and ask the student before creating the GitHub repo, pushing, deploying to Streamlit Cloud, or posting on LinkedIn (check the profile name is "Ilyass Aizzi").
