"""Check AI tone output: quotes must exist word-for-word in the text it read; scores clamped; labels fixed.
Pattern ported from project 1 (forensic-detector/src/forensic/ai_check.py)."""
from __future__ import annotations

import math
import re

GUIDANCE = {"raised", "maintained", "lowered", "withdrawn", "none_given", "unclear"}
MIN_QUOTE_WORDS, MAX_QUOTE_WORDS, MAX_EVIDENCE, MAX_SUMMARY_WORDS = 4, 30, 3, 60
_QUOTE_MAP = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'",
                            "–": "-", "—": "-", "\xa0": " ",
                            "\x91": "'", "\x92": "'", "\x93": '"', "\x94": '"'})


def normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s.translate(_QUOTE_MAP)).strip().lower()


def _clamp(v, lo: int = 1, hi: int = 10) -> int:
    f = float(v)
    if not math.isfinite(f):
        raise ValueError(f"score is not a finite number: {v!r}")
    return max(lo, min(hi, int(round(f))))


def _preview(quote: str, n: int = 8) -> str:
    """Keep only a short preview of a rejected quote, so no long transcript text is stored."""
    words = quote.split()
    return " ".join(words[:n]) + (" …" if len(words) > n else "")


def validate_tone(raw: dict, text: str) -> tuple[dict, list[str]]:
    for key in ("confidence_prepared", "confidence_qa"):
        if raw.get(key) is None:
            raise ValueError(f"AI output has no {key}")
    haystack = normalise(text)
    evidence, dropped, log = [], [], []
    items = raw.get("evidence")
    for e in items if isinstance(items, list) else []:
        if not isinstance(e, dict):
            log.append(f"dropped evidence item that is not an object: {type(e).__name__}")
            continue
        quote = str(e.get("quote", ""))
        n_words = len(quote.split())
        if n_words < MIN_QUOTE_WORDS or n_words > MAX_QUOTE_WORDS:
            dropped.append(_preview(quote))
            log.append(f"dropped quote (under {MIN_QUOTE_WORDS} or over {MAX_QUOTE_WORDS} words): {_preview(quote)!r}")
            continue
        if normalise(quote) not in haystack:
            dropped.append(_preview(quote))
            log.append(f"dropped quote not found in text: {_preview(quote)!r}")
            continue
        if len(evidence) < MAX_EVIDENCE:
            evidence.append({"quote": quote, "what_it_shows": str(e.get("what_it_shows", ""))})
    guidance = str(raw.get("guidance_direction", "")).strip().lower()
    defens = raw.get("qa_defensiveness")
    clean = {
        "confidence_prepared": _clamp(raw["confidence_prepared"]),
        "confidence_qa": _clamp(raw["confidence_qa"]),
        "guidance_direction": guidance if guidance in GUIDANCE else "unclear",
        "qa_defensiveness": _clamp(defens) if defens is not None else None,
        "evidence": evidence,
        "summary": " ".join(str(raw.get("summary", "")).split()[:MAX_SUMMARY_WORDS]),
        "dropped": dropped,
    }
    return clean, log
