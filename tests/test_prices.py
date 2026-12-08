import pandas as pd
import pytest

from tone.prices import day0, excess_return, get_prices, shift, yf_symbol

# Trading calendar: Mon 2020-07-27 .. Fri 2020-07-31, Mon 2020-08-03 (Tue 2020-08-04 is a fake holiday)
CAL = pd.DatetimeIndex(["2020-07-27", "2020-07-28", "2020-07-29", "2020-07-30", "2020-07-31",
                        "2020-08-03", "2020-08-05"])


def test_before_open_is_same_day():
    assert day0("2020-07-28 08:00:00", CAL) == (pd.Timestamp("2020-07-28"), True)


def test_during_session_is_same_day():
    assert day0("2020-07-28 11:00:00", CAL) == (pd.Timestamp("2020-07-28"), True)


def test_after_close_is_next_trading_day():
    assert day0("2020-07-31 16:30:00", CAL) == (pd.Timestamp("2020-08-03"), True)


def test_exactly_1600_counts_as_after_close():
    assert day0("2020-07-28 16:00:00", CAL) == (pd.Timestamp("2020-07-29"), True)


def test_weekend_call_moves_forward():
    assert day0("2020-08-01 10:00:00", CAL) == (pd.Timestamp("2020-08-03"), True)


def test_holiday_moves_forward():
    assert day0("2020-08-04 08:00:00", CAL) == (pd.Timestamp("2020-08-05"), True)


def test_midnight_time_unknown():
    assert day0("2020-07-29 00:00:00", CAL) == (pd.Timestamp("2020-07-29"), False)
    assert day0("2020-08-01 00:00:00", CAL) == (pd.Timestamp("2020-08-03"), False)


def test_odd_hours_are_time_unknown():
    assert day0("2020-07-29 05:00:00", CAL) == (pd.Timestamp("2020-07-29"), False)
    assert day0("2020-07-29 19:30:00", CAL) == (pd.Timestamp("2020-07-29"), False)
    assert day0("2020-07-29 07:00:00", CAL) == (pd.Timestamp("2020-07-29"), True)
    assert day0("2020-07-29 18:59:00", CAL) == (pd.Timestamp("2020-07-30"), True)


def test_date_only_time_unknown():
    assert day0("2020-07-29", CAL) == (pd.Timestamp("2020-07-29"), False)


def test_shift():
    assert shift(pd.Timestamp("2020-07-31"), 1, CAL) == pd.Timestamp("2020-08-03")
    assert shift(pd.Timestamp("2020-07-28"), -1, CAL) == pd.Timestamp("2020-07-27")
    assert shift(pd.Timestamp("2020-08-05"), 1, CAL) is None


def test_excess_return():
    idx = pd.DatetimeIndex(["2020-07-27", "2020-07-28"])
    stock = pd.Series([100.0, 110.0], index=idx)
    spy = pd.Series([100.0, 105.0], index=idx)
    assert excess_return(stock, spy, idx[0], idx[1]) == pytest.approx(0.05)


def test_excess_return_missing_price_none():
    idx = pd.DatetimeIndex(["2020-07-27", "2020-07-28"])
    stock = pd.Series([100.0], index=idx[:1])
    spy = pd.Series([100.0, 105.0], index=idx)
    assert excess_return(stock, spy, idx[0], idx[1]) is None
    assert excess_return(stock, spy, None, idx[1]) is None


def test_yf_symbol():
    assert yf_symbol("BRK.B") == "BRK-B"
    assert yf_symbol("AAPL") == "AAPL"


def test_get_prices_reads_cache_without_network(tmp_path):
    (tmp_path / "ACME.csv").write_text("Date,Close\n2020-07-27,10.0\n2020-07-28,11.0\n", encoding="utf-8")
    s = get_prices("ACME", tmp_path)
    assert list(s.values) == [10.0, 11.0]
    assert s.index[0] == pd.Timestamp("2020-07-27")


BCAL = pd.bdate_range("2020-06-01", "2020-12-31")


def test_windows_session_after_close():
    from tone.prices import return_windows
    a, b, c, d, known = return_windows("2020-07-28 16:30:00", BCAL, "session")
    assert known
    assert (a, b) == (pd.Timestamp("2020-07-28"), pd.Timestamp("2020-07-29"))   # r0: close d-1 -> close d0
    assert c == pd.Timestamp("2020-07-30") and d == BCAL[BCAL.get_loc(b) + 20]   # drift: d0+1 -> d0+20


def test_windows_unknown_time_uses_two_day_window():
    from tone.prices import return_windows
    a, b, c, d, known = return_windows("2020-07-29 00:00:00", BCAL, "session")
    assert not known
    assert (a, b, c) == (pd.Timestamp("2020-07-28"), pd.Timestamp("2020-07-30"), pd.Timestamp("2020-07-31"))
    assert d == BCAL[BCAL.get_loc(pd.Timestamp("2020-07-29")) + 20]


def test_windows_two_day_mode_ignores_known_time():
    from tone.prices import return_windows
    a, b, c, d, known = return_windows("2020-07-28 16:30:00", BCAL, "two_day")
    assert (a, b) == (pd.Timestamp("2020-07-27"), pd.Timestamp("2020-07-29"))


def test_beta_recovers_two_and_needs_120_days():
    import numpy as np
    from tone.prices import beta
    rng = np.random.default_rng(0)
    long_cal = pd.bdate_range("2019-01-01", "2020-12-31")
    m2 = pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.01, len(long_cal))), index=long_cal)
    s2 = pd.Series(100 * np.cumprod(1 + 2 * m2.pct_change().fillna(0).values), index=long_cal)
    assert abs(beta(s2, m2, long_cal[-1], long_cal) - 2.0) < 1e-6
    assert beta(s2.iloc[-100:], m2, long_cal[-1], long_cal) is None


def test_download_error_is_not_cached(tmp_path, monkeypatch):
    import yfinance

    def boom(*a, **k):
        raise ConnectionError("network blip")
    monkeypatch.setattr(yfinance, "download", boom)
    assert get_prices("BLIP", tmp_path).empty
    assert not (tmp_path / "BLIP.csv").exists()


def test_get_prices_empty_cache_means_unavailable(tmp_path):
    (tmp_path / "GONE.csv").write_text("Date,Close\n", encoding="utf-8")
    assert get_prices("GONE", tmp_path).empty
