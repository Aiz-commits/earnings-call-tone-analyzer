"""Free daily prices (yfinance, cached) and the day-0 / excess-return rules (spec §7.4)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

START, END = "2009-12-01", "2025-03-31"
CLOSE_HOUR = 16  # calls at or after 16:00 ET -> next trading day
TRUST_FROM, TRUST_TO = 7, 19  # call times outside [07:00, 19:00) are treated as unknown


def yf_symbol(symbol: str) -> str:
    return symbol.replace(".", "-")


def get_prices(symbol: str, cache_dir: Path) -> pd.Series:
    """Auto-adjusted daily closes. Cached as CSV; an empty CSV means 'not available'."""
    cache_dir = Path(cache_dir)
    path = cache_dir / f"{symbol}.csv"
    if not path.exists():
        import yfinance as yf
        cache_dir.mkdir(parents=True, exist_ok=True)
        try:
            df = yf.download(yf_symbol(symbol), start=START, end=END, auto_adjust=True,
                             progress=False, threads=False)
        except Exception:
            return pd.Series(dtype=float)  # transient failure: do NOT cache, retry next run
        close = df["Close"] if "Close" in df else pd.Series(dtype=float)
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close = close.dropna()
        out = pd.DataFrame({"Date": pd.to_datetime(close.index).strftime("%Y-%m-%d"), "Close": close.values})
        out.to_csv(path, index=False)
    df = pd.read_csv(path)
    if df.empty:
        return pd.Series(dtype=float)
    return pd.Series(df["Close"].astype(float).values, index=pd.to_datetime(df["Date"]))


def _on_or_after(day: pd.Timestamp, calendar: pd.DatetimeIndex) -> pd.Timestamp | None:
    pos = calendar.searchsorted(day)
    return calendar[pos] if pos < len(calendar) else None


def day0(call_dt: str, calendar: pd.DatetimeIndex) -> tuple[pd.Timestamp, bool]:
    ts = pd.Timestamp(call_dt)
    date = ts.normalize()
    # 00:00 or an hour outside 07:00-18:59 ET is treated as unknown (seen in data, e.g. 05:00 for an
    # after-close company) -> the caller uses the 2-day window.
    has_time = (len(call_dt.strip()) > 10 and (ts.hour, ts.minute, ts.second) != (0, 0, 0)
                and TRUST_FROM <= ts.hour < TRUST_TO)
    if has_time and ts.hour >= CLOSE_HOUR:
        date = date + pd.Timedelta(days=1)
    return _on_or_after(date, calendar), has_time


def shift(day: pd.Timestamp, n: int, calendar: pd.DatetimeIndex) -> pd.Timestamp | None:
    pos = calendar.get_loc(day) + n
    return calendar[pos] if 0 <= pos < len(calendar) else None


def return_windows(call_dt: str, calendar: pd.DatetimeIndex, mode: str) -> tuple:
    """(r0 start, r0 end, drift start, drift end, time_known) per config/preregistration.md."""
    d0, known = day0(call_dt, calendar)
    if d0 is None:
        return None, None, None, None, known
    if mode == "session" and known:
        return shift(d0, -1, calendar), d0, shift(d0, 1, calendar), shift(d0, 20, calendar), known
    c, _ = day0(call_dt[:10], calendar)  # call date (or next trading day)
    return shift(c, -1, calendar), shift(c, 1, calendar), shift(c, 2, calendar), shift(c, 20, calendar), known


def beta(px: pd.Series, spy: pd.Series, d0, calendar: pd.DatetimeIndex) -> float | None:
    """Exploratory market beta from daily returns, trading days -250..-11 before d0 (>= 120 days)."""
    a, b = shift(d0, -250, calendar), shift(d0, -11, calendar)
    if a is None or b is None:
        return None
    d = pd.concat([px.loc[a:b].pct_change(), spy.loc[a:b].pct_change()], axis=1, join="inner").dropna()
    if len(d) < 120:
        return None
    return float(np.cov(d.iloc[:, 0], d.iloc[:, 1])[0, 1] / d.iloc[:, 1].var())


def excess_return(stock: pd.Series, spy: pd.Series, start, end) -> float | None:
    if start is None or end is None:
        return None
    try:
        vals = [stock.loc[start], stock.loc[end], spy.loc[start], spy.loc[end]]
    except KeyError:
        return None
    if any(pd.isna(v) or v <= 0 for v in vals):
        return None
    s0, s1, m0, m1 = vals
    return float((s1 / s0 - 1) - (m1 / m0 - 1))
