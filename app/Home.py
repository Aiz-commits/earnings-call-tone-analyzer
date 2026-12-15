"""Earnings Call Tone — Home: the one-minute answer."""
import plotly.graph_objects as go
import streamlit as st

from data import load_ai_checks, load_funnel, load_tests, results_ready
from style import BG, BLUE, GRID, INK, MUTED, apply_style, card, footer, hero, html, stat

LINKS = [("Code on GitHub", "https://github.com/Aiz-commits/earnings-call-tone-analyzer"),
         ("My other project: Fraud Red-Flag Detector", "https://ai-forensic-red-flags.streamlit.app"),
         ("LinkedIn", "https://www.linkedin.com/in/ilyass-aizzi")]

st.set_page_config(page_title="Earnings Call Tone", page_icon="🎙️", layout="wide")
apply_style("Earnings Call Tone", "A student research project · 2026")
t, funnel = load_tests(), load_funnel()
if not results_ready(t):
    st.info("Results are not built yet. Run the scripts in order (00 to 07), then reload.")
    st.stop()
h1, h2, q = t["H1"], t["H2"], t["quintiles"]
leak = load_ai_checks().get("leak", {})

html(hero("The problem: reading between the lines",
          "When a CEO sounds unsure, does the ", "stock", " go down?",
          "Every few months, company bosses answer hard questions on a public call. They rarely say \"we have a problem\". "
          "They say \"possibly\" or \"uncertain\", and people with money in the company must guess what it means."))
problem = [("👥", "Who has the problem", "Anyone with savings in shares: they hear careful words, not a clear answer."),
           ("⚠️", "What goes wrong", "Some people panic and sell. Others miss a real warning. Both are guessing."),
           ("💰", "Why it matters", "A wrong guess can cost real money. So I tested it with data instead.")]
for col, (icon, title, body) in zip(st.columns(3), problem):
    with col:
        html(card(title, body, icon))

st.subheader("What I built: a test of 15 years of calls")
st.markdown("I counted the unsure words (hedge words like *possibly* or *uncertain*) managers use when analysts question "
            "them, then checked how each stock moved. Research only, not investment advice.")

# The headline sentence is chosen by Python from the pre-registered pass/fail flags, never hand-written.
if h1["pass"] and not h2["pass"]:
    answer = ("**A small link on the day, no reliable link after.** When managers hedge more in the Q&A, the stock "
              "does slightly worse on the reaction day. Over the next 20 trading days the link does not pass the "
              f"pre-registered threshold (p = {h2['p']:.3f}, needed < 0.0167).")
elif h1["pass"] and h2["pass"]:
    answer = ("**Yes, and it lasts.** More hedging goes with a worse reaction day and with the drift "
              "over the next 20 trading days.")
elif not h1["pass"] and h2["pass"]:
    answer = "**Not on the day, but later.** Hedging does not line up with the reaction day, but it does with the drift."
else:
    answer = "**No.** Hedging in the Q&A does not line up with the stock's reaction or its drift."
with st.container(border=True):
    st.markdown(f"**The answer:** {answer}")

stats = [(f"{h1['n']:,}", "earnings calls tested"),
         (f"{q['diff'] * 100:+.2f} pp", "most vs least hedging, reaction day (vs S&P 500)"),
         (f"{h2['n_firms']:,}", "companies")]
if leak.get("n"):
    stats.append((f"{leak['company_named_correctly']} of {leak['n']}", "hidden companies an AI still guessed"))
for col, (value, label) in zip(st.columns(len(stats)), stats):
    with col:
        html(stat(value, label))

st.subheader("How it works")
steps = [("📄", "1 · Data", f"{funnel.get('kept', 0):,} usable S&P 500 earnings-call transcripts (free dataset) and free daily stock prices."),
         ("🔤", "2 · Measure", "Python counts hedge words per 1,000 words managers speak in the Q&A. "
                              "An AI also reads 200 calls with names hidden."),
         ("🧪", "3 · Test", "The rules and pass mark were saved in git before any stock return was computed, "
                           "so the result could not be bent afterwards.")]
for col, (icon, title, body) in zip(st.columns(3), steps):
    with col:
        html(card(title, body, icon))

labels = ["1 · least", "2", "3", "4", "5 · most"]
vals = [m * 100 for m in q["means"]]
fig = go.Figure(go.Bar(
    x=labels, y=vals, marker=dict(color=BLUE, cornerradius=4), width=0.55,
    hovertemplate="Hedging group %{x}<br>Mean reaction-day excess return: %{y:+.2f}%<extra></extra>"))
fig.add_hline(y=0, line=dict(color=MUTED, width=1))
fig.update_layout(
    height=320, plot_bgcolor=BG, paper_bgcolor=BG, margin=dict(l=10, r=10, t=40, b=10),
    title=dict(text="Reaction-day return vs S&P 500, by how much managers hedge in Q&A", font=dict(size=14, color=INK)),
    xaxis=dict(title="Hedging group (fifths of all calls)", color=MUTED, type="category"),
    yaxis=dict(title="Mean excess return (%)", gridcolor=GRID, zeroline=False, color=MUTED, ticksuffix="%"))
st.plotly_chart(fig, width="stretch")
st.caption(f"Top − bottom group: {q['diff'] * 100:+.2f} percentage points "
           f"(95% bootstrap range {q['ci_low'] * 100:+.2f} to {q['ci_high'] * 100:+.2f}). "
           "A typical earnings-day move is about ±5%, so this is real but small.")

st.subheader("The four pre-registered questions")
rows = [
    ("H1", "More hedging ↔ worse reaction day?", f"ρ = {h1['rho']:+.3f}", f"{h1['p']:.1g}", h1["pass"]),
    ("H2", "Hedging ↔ drift over the next 20 days (after the reaction)?",
     f"coef = {h2['coef'] * 100:+.3f} pp per SD", f"{h2['p']:.2f}", h2["pass"]),
]
for k, question in [("H3", "AI-judged confidence ↔ reaction day?"), ("H4", "AI confidence vs word count (sanity)")]:
    r = t.get(k, {})
    if r.get("status") == "pending":
        rows.append((k, question, "pending — AI readings in progress", "–", None))
    else:
        rows.append((k, question, f"ρ = {r['rho']:+.3f}", f"{r['p']:.2g}", r.get("pass")))
st.table({"#": [r[0] for r in rows], "Question": [r[1] for r in rows], "Result": [r[2] for r in rows],
          "p-value": [r[3] for r in rows],
          "Passes (p < 0.0167)": ["yes" if r[4] else ("–" if r[4] is None else "no") for r in rows]})
if leak.get("n") and leak["company_named_correctly"] / leak["n"] > 0.5:
    st.warning(f"**Read H3 with care.** Even with names, people and dates hidden, an AI named the right company in "
               f"{leak['company_named_correctly']} of {leak['n']} test calls (and the year in "
               f"{leak['year_named_correctly']}). So the AI may partly *remember* how these stocks reacted. "
               "H1 and H2 use only Python word counts and are not affected.")
st.caption(f"Rules were written and committed before any return was computed. Bonferroni threshold p < 0.0167. "
           f"Calls: {funnel.get('total', 0):,} in the dataset → {funnel.get('kept', 0):,} usable → {h1['n']:,} with prices. "
           "See the Method page.")
html(footer(LINKS, "Built by Ilyass Aizzi, business student at Al Akhawayn University. "
                   "A student learning project — not investment advice."))
