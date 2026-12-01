"""Per-call text-free measures (spec §7.2): hedge rates for prepared remarks and Q&A answers."""
from __future__ import annotations

from tone.clean import word_count
from tone.hedge import hedge_rate
from tone.load import call_id
from tone.split import SplitCall


def _rate(texts: list[str], terms: list[str]) -> float:
    rate, words = hedge_rate(texts, terms)
    return rate if words else float("nan")


def measure_call(row: dict, split: SplitCall, terms: list[str]) -> dict:
    first = split.first_speaker
    prep = [t for _, t in split.prepared_mgmt]
    qa = [t for _, t in split.qa_mgmt]
    words_prep, words_qa = word_count(prep), word_count(qa)
    first_words = word_count([t for s, t in split.prepared_mgmt if s == first])
    hedge_prep, hedge_qa = _rate(prep, terms), _rate(qa, terms)
    return {
        "call_id": call_id(row["symbol"], row["date"]),
        "row_index": row["row_index"],
        "symbol": row["symbol"],
        "company_name": row["company_name"],
        "call_dt": row["date"],
        "year": int(row["date"][:4]),
        "words_prep": words_prep,
        "words_qa": words_qa,
        "hedge_prep": hedge_prep,
        "hedge_qa": hedge_qa,
        "hedge_gap": hedge_qa - hedge_prep,
        "first_speaker_share": first_words / words_prep if words_prep else float("nan"),
        "hedge_prep_no_first": _rate([t for s, t in split.prepared_mgmt if s != first], terms),
        "hedge_qa_no_first": _rate([t for s, t in split.qa_mgmt if s != first], terms),
    }
