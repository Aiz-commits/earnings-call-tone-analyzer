"""Step 02: cache prices, check price availability and call-time quality. Computes NO returns."""
import json
import time
from pathlib import Path

import pandas as pd

from tone.prices import day0, get_prices, shift

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache" / "prices"
OUT = ROOT / "results"
AFTER_CLOSE = ["AAPL", "MSFT", "NVDA", "GOOGL", "META"]  # NVDA replaces AMZN (no kept 2019 AMZN call)
BEFORE_OPEN = ["JPM", "WMT", "JNJ", "PG", "KO"]


def load(symbol: str) -> pd.Series:
    fresh = not (CACHE / f"{symbol}.csv").exists()
    s = get_prices(symbol, CACHE)
    if fresh:
        time.sleep(0.5)
    return s


def main() -> None:
    m = pd.read_parquet(OUT / "call_measures.parquet")
    spy = load("SPY")
    cal = spy.index
    unpriced_calls, unpriced_symbols, time_unknown = [], [], 0
    for i, (sym, grp) in enumerate(m.groupby("symbol")):
        px = load(sym)
        if px.empty:
            unpriced_symbols.append(sym)
        for cid, dt in zip(grp["call_id"], grp["call_dt"]):
            d0, known = day0(dt, cal)
            time_unknown += not known
            prev = shift(d0, -1, cal) if d0 is not None else None
            if px.empty or prev is None or d0 not in px.index or prev not in px.index:
                unpriced_calls.append(cid)
        if i % 50 == 0:
            print(f"{i} symbols done", flush=True)

    checks = []
    for sym, session in [(s, "after_close") for s in AFTER_CLOSE] + [(s, "before_open") for s in BEFORE_OPEN]:
        rows = m[(m.symbol == sym) & (m.year == 2019)].sort_values("call_dt")
        if rows.empty:
            checks.append({"call_id": None, "symbol": sym, "call_dt": None,
                           "expected_session": session, "ok": False})
            continue
        dt = rows.iloc[0]["call_dt"]
        ts = pd.Timestamp(dt)
        hour = ts.hour + ts.minute / 60
        ok = hour >= 16 if session == "after_close" else hour < 9.5
        checks.append({"call_id": rows.iloc[0]["call_id"], "symbol": sym, "call_dt": dt,
                       "expected_session": session, "ok": bool(ok)})

    cov = {"priced_calls": int(len(m) - len(unpriced_calls)),
           "unpriced_calls": len(unpriced_calls),
           "unpriced_symbols": sorted(unpriced_symbols),
           "time_missing_share": round(time_unknown / len(m), 4),
           "time_check": checks,
           "unpriced_call_ids": sorted(unpriced_calls)}
    (OUT / "price_coverage.json").write_text(json.dumps(cov, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in cov.items() if k != "unpriced_call_ids"}, indent=2))


if __name__ == "__main__":
    main()
