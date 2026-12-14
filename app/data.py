"""Loaders for the Streamlit app. The app reads only small committed files in results/ and config/."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def _json(name: str) -> dict:
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


@st.cache_data
def load_measures() -> pd.DataFrame:
    return pd.read_parquet(RES / "call_measures_returns.parquet")


@st.cache_data
def load_tests() -> dict:
    return _json("tests.json")


@st.cache_data
def load_funnel() -> dict:
    return _json("funnel.json")


@st.cache_data
def load_ai_checks() -> dict:
    return _json("ai_checks.json")


def results_ready(tests: dict) -> bool:
    """True when tests.json holds the parts the Home and Method pages read."""
    return all(k in tests for k in ("H1", "H2", "quintiles"))


@st.cache_data
def unpriced_symbol_count() -> int:
    return len(_json("price_coverage.json").get("unpriced_symbols", []))


@st.cache_data
def list_ai_calls() -> list[str]:
    return sorted(p.stem for p in (RES / "ai").glob("*.json"))


@st.cache_data
def load_ai(call_id: str) -> dict:
    if call_id not in list_ai_calls():  # only files we published; no arbitrary paths
        raise ValueError("unknown call")
    return json.loads((RES / "ai" / f"{call_id}.json").read_text(encoding="utf-8"))


@st.cache_data
def load_hedge_words() -> list[str]:
    lines = (ROOT / "config" / "hedge_words.txt").read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]
