"""Leak check: did the AI name the hidden company? (moved here from scripts/06 so it can be tested)."""
from __future__ import annotations

from tone.anonymise import name_variants

MIN_GUESS = 3  # a guess like "a" or "in" sits inside almost every name and must not count


def company_hit(guess: str, company: str) -> bool:
    g = (guess or "").strip().lower()
    if len(g) < MIN_GUESS or g == "unknown":
        return False
    return any(v.lower() in g or g in v.lower() for v in name_variants(company) if len(v) >= MIN_GUESS)
