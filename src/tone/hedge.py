"""Hedge-word rate per 1,000 management words (spec §7.2). Python counts; the AI never does."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from tone.clean import word_count

BOILERPLATE = ("forward-looking", "safe harbor", "risk factors", "securities act",
               "form 10-k", "10-q", "non-gaap")
_SENT = re.compile(r"(?<=[.!?])\s+")
_VARIANT = re.compile(r"^(.*)\((\w+)\)$")
_MAY = re.compile(r"\bmay\b")


def load_hedge_list(path: Path) -> list[str]:
    terms: list[str] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if not line or line.startswith("#"):
            continue
        m = _VARIANT.match(line)
        terms.extend([m.group(1), m.group(1) + m.group(2)] if m else [line])
    return sorted(set(terms))


def strip_boilerplate(text: str) -> str:
    keep = [s for s in _SENT.split(text) if not any(b in s.lower() for b in BOILERPLATE)]
    return " ".join(keep).strip()


@lru_cache(maxsize=8)
def _pattern(terms: tuple[str, ...]) -> re.Pattern | None:
    others = sorted((t for t in terms if t != "may"), key=len, reverse=True)
    if not others:
        return None
    return re.compile(r"\b(?:" + "|".join(re.escape(t) for t in others) + r")\b", re.IGNORECASE)


def count_hedges(text: str, terms: list[str]) -> int:
    pat = _pattern(tuple(sorted(set(terms))))
    n = len(pat.findall(text)) if pat else 0
    if "may" in terms:
        n += len(_MAY.findall(text))
    return n


def hedge_rate(texts: list[str], terms: list[str]) -> tuple[float, int]:
    text = strip_boilerplate("\n".join(texts))
    words = word_count([text])
    if words == 0:
        return 0.0, 0
    return count_hedges(text, terms) * 1000 / words, words
