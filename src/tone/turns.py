"""Repair speaker labels in older transcripts (found in Task 4 diagnosis, ~2014-2018 format):
header turns ("Executives"/"Analysts" name lists), "Name - Company," labels, and sentence fragments
stored as a speaker label (they continue the previous speaker)."""
from __future__ import annotations

HEADERS = {"executives", "analysts", "corporate participants", "conference call participants",
           "participants", "company representatives", "company participants"}
PARTICLES = {"de", "van", "von", "da", "di", "la", "le", "del", "der", "den", "du", "dos", "das", "bin", "al"}
MAX_NAME_WORDS = 5


def _clean_name(speaker: str) -> str:
    return speaker.split(" - ")[0].strip().rstrip(",").strip()


def _is_fragment(name: str) -> bool:
    words = name.split()
    if len(words) > MAX_NAME_WORDS:
        return True
    return any(w[0].islower() and w.lower() not in PARTICLES for w in words if w[0].isalpha())


def normalise_turns(turns: list[dict]) -> list[dict]:
    out: list[dict] = []
    for t in turns:
        raw = t["speaker"] or ""
        if raw.strip().lower() in HEADERS:
            continue
        name = _clean_name(raw)
        if _is_fragment(name):
            if out:
                out[-1] = {"speaker": out[-1]["speaker"], "text": f"{out[-1]['text']} {raw.strip()} {t['text']}"}
            else:
                out.append({"speaker": "Unknown", "text": f"{raw.strip()} {t['text']}"})
            continue
        out.append({"speaker": name, "text": t["text"]})
    return out
