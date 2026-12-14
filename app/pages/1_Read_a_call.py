"""Read one of the AI-read calls: scores, guidance, verified quotes, and what the stock did."""
import streamlit as st

from data import list_ai_calls, load_ai, load_measures
from style import apply_style, footer, html, page_header

LINKS = [("Code on GitHub", "https://github.com/Aiz-commits/earnings-call-tone-analyzer"),
         ("LinkedIn", "https://www.linkedin.com/in/ilyass-aizzi")]

st.set_page_config(page_title="Read a call", page_icon="🎙️", layout="wide")
apply_style("Earnings Call Tone", "A student research project · 2026")
page_header("Read a call", "The AI read each call blind: company, people, dates and websites were hidden. "
            "Every quote below was checked word-for-word by Python against the text the AI read.")

calls = list_ai_calls()
if not calls:
    st.info("AI readings are not available yet.")
    st.stop()
m = load_measures().set_index("call_id")
cid = st.selectbox("Call", calls, format_func=lambda c: f"{c.split('_')[0]} — {c.split('_')[1]}")
ai = load_ai(cid)
row = m.loc[cid] if cid in m.index else None

c1, c2, c3, c4 = st.columns(4)
c1.metric("Confidence, prepared", f"{ai['confidence_prepared']}/10")
c2.metric("Confidence, Q&A", f"{ai['confidence_qa']}/10")
c3.metric("Q&A defensiveness", f"{ai['qa_defensiveness']}/10" if ai.get("qa_defensiveness") else "–")
c4.metric("Guidance", ai["guidance_direction"].replace("_", " "))
st.markdown("**AI summary:**")
st.text(ai["summary"])  # AI-written text shown as plain text, never as markdown

st.subheader("Evidence (verified quotes)")
for e in ai["evidence"]:
    st.text(f"“{e['quote']}”")
    st.caption(e["what_it_shows"])

if row is not None:
    st.subheader("What Python measured")
    d1, d2, d3 = st.columns(3)
    d1.metric("Hedge words per 1,000, Q&A", f"{row['hedge_qa']:.1f}")
    d2.metric("Reaction day vs S&P 500", f"{row['r0'] * 100:+.2f}%" if row["r0"] == row["r0"] else "–")
    d3.metric("Next 20 days vs S&P 500", f"{row['r_drift'] * 100:+.2f}%" if row["r_drift"] == row["r_drift"] else "–")
st.caption("One call proves nothing — see Home for the result across all calls. Research only, not investment advice.")

html(footer(LINKS, "A student learning project by Ilyass Aizzi — not investment advice."))
