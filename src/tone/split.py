"""Split a call into prepared remarks and Q&A; tag management speakers (spec §7.1)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SplitCall:
    prepared_mgmt: list[tuple[str, str]]
    qa_mgmt: list[tuple[str, str]]
    mgmt_speakers: list[str]
    first_speaker: str
    qa_start: int


def _is_operator(speaker: str) -> bool:
    return speaker.strip().lower() == "operator"


def _find_qa_start(turns: list[dict]) -> int | None:
    seen_person = False
    for i, t in enumerate(turns):
        if _is_operator(t["speaker"]):
            if seen_person and "question" in t["text"].lower():
                return i
        else:
            seen_person = True
    # Fallback: first new speaker whose turn ends with "?" after someone has spoken.
    seen: set[str] = set()
    for i, t in enumerate(turns):
        sp = t["speaker"]
        if _is_operator(sp):
            continue
        if seen and sp not in seen and t["text"].strip().endswith("?"):
            return i
        seen.add(sp)
    return None


def split_call(turns: list[dict]) -> SplitCall | None:
    qa_start = _find_qa_start(turns)
    if qa_start is None:
        return None
    mgmt: list[str] = []
    for t in turns[:qa_start]:
        if not _is_operator(t["speaker"]) and t["speaker"] not in mgmt:
            mgmt.append(t["speaker"])
    if not mgmt:
        return None
    mset = set(mgmt)
    return SplitCall(
        prepared_mgmt=[(t["speaker"], t["text"]) for t in turns[:qa_start] if t["speaker"] in mset],
        qa_mgmt=[(t["speaker"], t["text"]) for t in turns[qa_start:] if t["speaker"] in mset],
        mgmt_speakers=mgmt,
        first_speaker=mgmt[0],
        qa_start=qa_start,
    )
