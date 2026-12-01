"""Check AI tone output: quotes must exist word-for-word in the text it read; scores clamped; labels fixed.
Pattern ported from project 1 (forensic-detector/src/forensic/ai_check.py)."""
from __future__ import annotations

import re

GUIDANCE = {"raised", "maintained", "lowered", "withdrawn", "none_given", "unclear"}
MAX_QUOTE_WORDS, MAX_EVIDENCE, MAX_SUMMARY_WORDS = 30, 3, 60
_QUOTE_MAP = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'",
                            "–": "-", "—": "-", "\xa0": " ",
                            "\x91": "'", "\x92": "'", "\x93": '"', "\x94": '"'})


def normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s.translate(_QUOTE_MAP)).strip().lower()


def _clamp(v, lo: int = 1, hi: int = 10) -> int:
    return max(lo, min(hi, int(round(float(v)))))


def validate_tone(raw: dict, text: str) -> tuple[dict, list[str]]:
    for key in ("confidence_prepared", "confidence_qa"):
        if raw.get(key) is None:
            raise ValueError(f"AI output has no {key}")
    haystack = normalise(text)
    evidence, dropped, log = [], [], []
    for e in raw.get("evidence") or []:
        quote = str((e or {}).get("quote", ""))
        if not quote or len(quote.split()) > MAX_QUOTE_WORDS:
            dropped.append(quote)
            log.append(f"dropped quote (empty or over {MAX_QUOTE_WORDS} words): {quote!r}")
            continue
        if normalise(quote) not in haystack:
            dropped.append(quote)
            log.append(f"dropped quote not found in text: {quote!r}")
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
