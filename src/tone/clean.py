"""Keep/drop rules and de-duplication for calls (spec §7.1)."""
from __future__ import annotations

import re

from tone.load import call_id
from tone.split import SplitCall

START, END = "2010-01-01", "2024-12-31"
MIN_CHARS, MIN_PREP_WORDS, MIN_QA_WORDS = 20_000, 500, 300
_WORD = re.compile(r"[A-Za-z']+")


def word_count(texts: list[str]) -> int:
    return sum(len(_WORD.findall(t)) for t in texts)


def drop_reason(row: dict, split: SplitCall | None) -> str | None:
    day = row["date"][:10]
    if not (START <= day <= END):
        return "out_of_window"
    if len(row["content"]) < MIN_CHARS:
        return "too_short"
    if split is None:
        return "no_qa"
    if word_count([t for _, t in split.prepared_mgmt]) < MIN_PREP_WORDS:
        return "few_prepared_words"
    if word_count([t for _, t in split.qa_mgmt]) < MIN_QA_WORDS:
        return "few_qa_words"
    return None


def dedupe(rows: list[dict]) -> list[dict]:
    best: dict[str, dict] = {}
    for r in rows:
        key = call_id(r["symbol"], r["date"])
        cur = best.get(key)
        if cur is None or len(r["content"]) > len(cur["content"]) or (
                len(r["content"]) == len(cur["content"]) and r["row_index"] < cur["row_index"]):
            best[key] = r
    return list(best.values())
