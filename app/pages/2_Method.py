"""Method: data funnel, word list, rules, checks, limitations."""
import streamlit as st

from data import load_ai_checks, load_funnel, load_hedge_words, load_tests, results_ready, unpriced_symbol_count
from style import apply_style, footer, html, page_header

LINKS = [("Code on GitHub", "https://github.com/Aiz-commits/earnings-call-tone-analyzer"),
         ("LinkedIn", "https://www.linkedin.com/in/ilyass-aizzi")]

st.set_page_config(page_title="Method", page_icon="🎙️", layout="wide")
apply_style("Earnings Call Tone", "A student research project · 2026")
page_header("Method", "Where the data comes from, how tone is measured, and the rules fixed in advance.")
t, f, checks = load_tests(), load_funnel(), load_ai_checks()
if not results_ready(t):
    st.info("Results are not built yet. Run the scripts in order (00 to 07), then reload.")
    st.stop()

st.subheader("1 · Data")
st.markdown(
    "Transcripts: the free Hugging Face dataset `kurry/sp500_earnings_transcripts` (MIT label). "
    "Transcripts are **not** republished here — only scores and short verified quotes. "
    "Prices: free Yahoo Finance daily closes (adjusted), compared with the S&P 500 ETF (SPY).")
dropped = f.get("dropped", {})
st.table({"Step": ["Calls in dataset"] + [f"Dropped: {k.replace('_', ' ')}" for k in dropped] +
                  ["Dropped: duplicates", "Usable calls", "With prices on the reaction day"],
          "Calls": [f"{f.get('total', 0):,}"] + [f"−{v:,}" for v in dropped.values()] +
                   [f"−{f.get('duplicates', 0):,}", f"{f.get('kept', 0):,}", f"{t['H1']['n']:,}"]})

st.subheader("2 · Two ways to measure tone")
st.markdown(
    "- **Python word count (all calls):** hedge words per 1,000 words spoken by management in the Q&A. "
    "The word list was written and frozen before any stock return was computed. Legal 'forward-looking "
    "statements' sentences are removed first, and the month 'May' is not counted.\n"
    "- **AI reading (200 random calls):** an AI reads the anonymised call and scores confidence, guidance "
    "direction and Q&A defensiveness. It never counts or calculates. Python drops any quote not found "
    "word-for-word in the text.")
with st.expander(f"The {len(load_hedge_words())} hedge terms"):
    st.write(", ".join(load_hedge_words()))

st.subheader("3 · Rules fixed in advance")
st.markdown(
    "- **Reaction day:** call before 16:00 ET → that day; after the close → next trading day. Unclear call "
    "times use a 2-day window.\n"
    "- **Reaction return** = stock minus S&P 500 on that day. **Drift** = stock minus S&P 500 over the next "
    "20 trading days.\n"
    "- Four questions (H1–H4), one statistic each, pass only if p < 0.0167 (0.05 split three ways).\n"
    "- Full text: `config/preregistration.md`, committed before any return existed (check the git history).")

st.subheader("4 · Checks on the AI")
leak, cons = checks.get("leak", {}), checks.get("consistency", {})
if leak.get("n"):
    st.markdown(f"- **Leak check:** on {leak['n']} hidden calls the AI named the right company "
                f"{leak['company_named_correctly']} times and the right year {leak['year_named_correctly']} times.")
if cons.get("n"):
    st.markdown(f"- **Consistency:** {cons['n']} calls read twice by fresh AI readers; "
                f"same guidance label {cons['same_guidance_share']:.0%} of the time, average gap in Q&A "
                f"confidence {cons['mean_abs_diff_confidence_qa']:.1f} points.")
if not leak.get("n") and not cons.get("n"):
    st.markdown("- Leak and consistency checks run with the AI readings (in progress).")

st.subheader("5 · Limits — read before quoting")
h2_line = ("it passes the threshold." if t["H2"]["pass"] else
           f"no reliable link at the pre-registered threshold (p = {t['H2']['p']:.3f}).")
st.markdown(
    "- **The obvious confound:** good quarters make managers confident *and* lift the stock. So the reaction-day "
    f"link mostly says 'tone reflects the news'. The real question is the drift (H2): {h2_line}\n"
    "- No earnings-surprise data (not free), so the reaction day stands in for 'the news'.\n"
    f"- Mostly large US companies that are still listed; {unpriced_symbol_count()} delisted tickers could not be priced.\n"
    "- With 200 calls, the AI test can only see fairly strong links (|ρ| above about 0.2).\n"
    "- Product names were not hidden from the AI.\n"
    "- Research and education only. Not investment advice.")

html(footer(LINKS, "A student learning project by Ilyass Aizzi — not investment advice."))
