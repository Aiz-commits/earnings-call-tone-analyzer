"""Step 04: write anonymised text for the 200 sampled calls to data/ai_inputs/ (git-ignored), then
check that no company name, ticker or year is left."""
import re
from pathlib import Path

import pandas as pd

from tone.anonymise import anonymise, name_variants
from tone.load import call_id, iter_calls
from tone.split import split_call

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "ai_inputs"
YEAR = re.compile(r"\b(?:19[9]\d|20[0-2]\d|2030)\b")


def leaks(text: str, company: str, symbol: str) -> list[str]:
    found = [v for v in name_variants(company) if re.search(rf"(?<![\w]){re.escape(v)}(?![\w])", text)]
    if len(symbol) >= 2 and re.search(rf"(?<![\w.]){re.escape(symbol)}(?![\w])", text):
        found.append(symbol)
    found += YEAR.findall(text)[:3]
    return found


def main() -> None:
    sample = pd.read_csv(ROOT / "data" / "ai_sample.csv")
    names = dict(zip(sample["row_index"], sample["company_name"]))  # filled names (Task 6)
    OUT.mkdir(parents=True, exist_ok=True)
    problems = {}
    for row in iter_calls(ROOT / "data" / "raw" / "part-0.parquet"):
        if row["row_index"] not in names:
            continue
        cid = call_id(row["symbol"], row["date"])
        company = names[row["row_index"]]
        text = anonymise(row["turns"], split_call(row["turns"]), company, row["symbol"])
        (OUT / f"{cid}.txt").write_text(text, encoding="utf-8")
        bad = leaks(text, company, row["symbol"])
        if bad:
            problems[cid] = bad
    written = len(list(OUT.glob("*.txt")))
    print(f"written {written}/200; files with leftovers: {len(problems)}")
    for cid, bad in list(problems.items())[:20]:
        print(" ", cid, bad)


if __name__ == "__main__":
    main()
