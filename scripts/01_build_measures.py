"""Step 01: stream all calls -> split -> filter -> de-duplicate -> text-free measures + funnel."""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from tone.clean import drop_reason
from tone.hedge import load_hedge_list
from tone.load import call_id, iter_calls
from tone.measures import measure_call
from tone.split import split_call

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "part-0.parquet"
OUT = ROOT / "results"


def main() -> None:
    terms = load_hedge_list(ROOT / "config" / "hedge_words.txt")
    total, dropped = 0, Counter()
    best: dict[str, tuple[int, int, dict]] = {}   # call_id -> (content length, row_index, measures)
    for row in iter_calls(RAW):
        total += 1
        split = split_call(row["turns"])
        reason = drop_reason(row, split)
        if reason:
            dropped[reason] += 1
            continue
        key = call_id(row["symbol"], row["date"])
        cand = (len(row["content"]), row["row_index"])
        cur = best.get(key)
        # same rule as tone.clean.dedupe: longest content, ties -> lowest row_index
        if cur is None or cand[0] > cur[0] or (cand[0] == cur[0] and cand[1] < cur[1]):
            best[key] = (*cand, measure_call(row, split, terms))
        if total % 2000 == 0:
            print(f"{total} rows read, {len(best)} kept so far", flush=True)
    kept_rows = [m for _, _, m in best.values()]
    usable = total - sum(dropped.values())
    funnel = {"total": total, "dropped": dict(dropped.most_common()),
              "duplicates": usable - len(kept_rows), "kept": len(kept_rows)}
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(kept_rows).sort_values("call_id").to_parquet(OUT / "call_measures.parquet", index=False)
    (OUT / "funnel.json").write_text(json.dumps(funnel, indent=2), encoding="utf-8")
    print(json.dumps(funnel, indent=2))


if __name__ == "__main__":
    main()
