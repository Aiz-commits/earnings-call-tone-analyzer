"""Step 03: draw the 200-call AI sample (seed 2026) + leak/consistency subsets (seed 2027)."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def main() -> None:
    m = pd.read_parquet(RES / "call_measures.parquet")
    cov = json.loads((RES / "price_coverage.json").read_text(encoding="utf-8"))
    unpriced = set(cov["unpriced_call_ids"])
    day = m["call_dt"].str[:10]
    pool = m[~m["call_id"].isin(unpriced) & (day >= "2015-01-01") & (day <= "2024-12-31")]
    sample = pool.sample(n=200, random_state=2026)[["call_id", "row_index", "symbol", "company_name", "call_dt"]]
    sample = sample.sort_values("call_id").reset_index(drop=True)
    # Fill empty company names (needed only to hide them from the AI): same symbol's other calls,
    # then the Yahoo Finance long name. Selection above is unchanged.
    known = m[m["company_name"].fillna("") != ""].groupby("symbol")["company_name"].first()
    for i, r in sample.iterrows():
        if str(r["company_name"] or "").strip() and str(r["company_name"]) != "nan":
            continue
        name = known.get(r["symbol"], "")
        if not name:
            import yfinance as yf
            info = yf.Ticker(r["symbol"].replace(".", "-")).info or {}
            name = info.get("longName") or info.get("shortName") or ""
        sample.at[i, "company_name"] = name
    order = sample.sample(frac=1, random_state=2027).index
    sample["leak_check"] = sample.index.isin(order[:20])
    sample["consistency_check"] = sample.index.isin(order[20:40])
    sample.to_csv(ROOT / "data" / "ai_sample.csv", index=False)
    print(f"pool {len(pool)} calls -> sample {len(sample)} (unique {sample.call_id.nunique()}), "
          f"leak {sample.leak_check.sum()}, consistency {sample.consistency_check.sum()}")


if __name__ == "__main__":
    main()
