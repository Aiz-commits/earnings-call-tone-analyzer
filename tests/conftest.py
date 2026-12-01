from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

SCHEMA = pa.schema([
    ("symbol", pa.string()),
    ("quarter", pa.int64()),
    ("year", pa.int64()),
    ("date", pa.string()),
    ("content", pa.string()),
    ("structured_content", pa.list_(pa.struct([("speaker", pa.string()), ("text", pa.string())]))),
    ("company_name", pa.string()),
    ("company_id", pa.float64()),
])

CLEAN_TURNS = [
    {"speaker": "Operator", "text": "Welcome to the Acme Corp call."},
    {"speaker": "Jane Doe", "text": "Revenue grew and we may see headwinds."},
    {"speaker": "Operator", "text": "We will now begin the question-and-answer session."},
    {"speaker": "Bob Analyst", "text": "Can you talk about margins?"},
    {"speaker": "Jane Doe", "text": "Margins were strong."},
]


def _content(turns):
    return "\n".join(f"{t['speaker']}: {t['text']}" for t in turns)


@pytest.fixture
def tiny_parquet(tmp_path: Path) -> Path:
    rows = [
        {"symbol": "ACME", "quarter": 2, "year": 2020, "date": "2020-07-30 17:00:00",
         "content": _content(CLEAN_TURNS) + " " + "x" * 300, "structured_content": CLEAN_TURNS,
         "company_name": "Acme Corp.", "company_id": 1.0},
        {"symbol": "EFX", "quarter": 1, "year": 2007, "date": "2007-04-19 08:00:00",
         "content": " Executives", "structured_content": [],
         "company_name": "Equifax Inc.", "company_id": 2.0},
        {"symbol": "ACME", "quarter": 2, "year": 2020, "date": "2020-07-30 17:00:00",
         "content": _content(CLEAN_TURNS), "structured_content": CLEAN_TURNS,
         "company_name": "Acme Corp.", "company_id": 1.0},
    ]
    path = tmp_path / "tiny.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), path)
    return path
