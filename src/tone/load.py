"""Stream the transcript parquet in small batches (never load the 1.8 GB file whole)."""
from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pyarrow.parquet as pq

from tone.turns import normalise_turns

COLUMNS = ["symbol", "company_name", "date", "content", "structured_content"]


def call_id(symbol: str, date: str) -> str:
    return f"{symbol}_{date[:10]}"


def iter_calls(path: Path, batch_size: int = 500) -> Iterator[dict]:
    row_index = 0
    for batch in pq.ParquetFile(path).iter_batches(batch_size=batch_size, columns=COLUMNS):
        for rec in batch.to_pylist():
            yield {
                "row_index": row_index,
                "symbol": rec["symbol"] or "",
                "company_name": rec["company_name"] or "",
                "date": rec["date"] or "",
                "content": rec["content"] or "",
                "turns": normalise_turns([{"speaker": t["speaker"] or "", "text": t["text"] or ""}
                                          for t in (rec["structured_content"] or [])]),
            }
            row_index += 1
