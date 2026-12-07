"""Blind the AI: hide company, ticker, people and dates before it reads a call (spec §7.3)."""
from __future__ import annotations

import re

from tone.split import SplitCall, _is_operator

_SUFFIX = re.compile(r",?\s+(Inc\.?|Incorporated|Corp\.?|Corporation|Company|Co\.?|Ltd\.?|Limited|plc|PLC|"
                     r"Holdings?|Group|N\.V\.|S\.A\.|L\.P\.)$")
STOP_FIRST = {"General", "American", "United", "International", "First", "National", "Southern", "Western",
              "Eastern", "Northern", "Public", "Applied", "Advanced", "Digital", "Global", "Universal",
              "Consolidated", "Federal", "Royal", "Union", "Texas", "Bank", "Health", "Life", "Energy"}
STOP_PERSON = {"Will", "Mark", "Bill", "May", "June", "April", "Rich", "Price", "Long", "Young", "Hope",
               "Grant", "Chase", "Sharp", "Best", "Love", "Gold", "Wells", "Ford", "Black", "White", "Green",
               "Brown", "King", "Day", "Mr", "Mrs", "Ms", "Dr", "Jr", "Sr", "III"}
_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December|"
           "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec")
_MONTH_YEAR = re.compile(rf"\b(?:{_MONTHS})\.?\s+(?:\d{{1,2}},?\s+)?(?:19[9]\d|20[0-2]\d|2030)\b")
_YEAR = re.compile(r"\b(?:19[9]\d|20[0-2]\d|2030)\b")
_WEBSITE = re.compile(r"\b(?:https?://)?(?:[\w-]+\.)+(?:com|net|org|io|co|us|biz|info)\b(?:/[\w./-]*)?",
                      re.IGNORECASE)


def name_variants(company_name: str) -> list[str]:
    name = company_name.strip()
    out = {name}
    base = re.sub(r"^The\s+", "", name)
    prev = None
    while prev != base:
        prev, base = base, _SUFFIX.sub("", base).strip()
    if base:
        out.add(base)
    first = re.split(r"\s+", base)[0] if base else ""
    if len(first) >= 4 and first not in STOP_FIRST:
        out.add(first)
    return sorted((v for v in out if v), key=len, reverse=True)


def _alternation(words: list[str]) -> str:
    return "|".join(re.escape(w) for w in sorted(set(words), key=len, reverse=True))


def anonymise(turns: list[dict], split: SplitCall, company_name: str, symbol: str) -> str:
    mgmt = split.mgmt_speakers
    roles: dict[str, str] = {}
    analysts = 0
    for t in turns:
        sp = t["speaker"]
        if sp in roles:
            continue
        if _is_operator(sp):
            roles[sp] = "Operator"
        elif sp in mgmt:
            roles[sp] = f"Executive {mgmt.index(sp) + 1}"
        else:
            analysts += 1
            roles[sp] = f"Analyst {analysts}"

    person_map: dict[str, str] = {}
    for sp, role in roles.items():
        if role == "Operator":
            continue
        if len(sp.strip()) >= 3:  # an empty name would match between every character
            person_map.setdefault(sp.strip(), role)
        for part in re.findall(r"[A-Za-z][A-Za-z'\-]+", sp):
            if len(part) >= 3 and part not in STOP_PERSON:
                person_map.setdefault(part, role)

    company_re = re.compile(r"(?:\b[Tt]he\s+)?(?<![\w])(?:" + _alternation(name_variants(company_name)) + r")(?![\w])")
    person_re = re.compile(r"\b(?:" + _alternation(list(person_map)) + r")\b") if person_map else None
    ticker_parts = [rf"\b(NYSE|NASDAQ|Nasdaq|NasdaqGS)\s*:\s*{re.escape(symbol)}\b"]
    if len(symbol) >= 2:
        ticker_parts.append(rf"(?<![\w.]){re.escape(symbol)}(?![\w])")
    ticker_re = re.compile("|".join(ticker_parts))

    def clean(text: str) -> str:
        text = _WEBSITE.sub("[WEBSITE]", text)
        text = company_re.sub("the Company", text)
        if person_re:
            text = person_re.sub(lambda m: person_map[m.group(0)], text)
        text = ticker_re.sub(lambda m: f"{m.group(1)}: [TICKER]" if m.group(1) else "[TICKER]", text)
        text = _MONTH_YEAR.sub("[DATE]", text)
        return _YEAR.sub("[DATE]", text)

    lines = []
    for i, t in enumerate(turns):
        if i == split.qa_start:
            lines.append("--- Q&A ---")
        lines.append(f"{roles[t['speaker']]}: {clean(t['text'])}")
    return "\n".join(lines)
