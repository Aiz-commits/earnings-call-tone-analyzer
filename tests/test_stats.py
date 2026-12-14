import numpy as np
import pandas as pd
import pytest

from tone.stats import h2_ols, quintile_spread, spearman_ci, zscore_within_year


def test_zscore_within_year():
    df = pd.DataFrame({"year": [2010] * 3 + [2011] * 3, "x": [1.0, 2.0, 3.0, 10.0, 20.0, 30.0]})
    z = zscore_within_year(df, "x")
    for y in (2010, 2011):
        part = z[df.year == y]
        assert part.mean() == pytest.approx(0.0)
        assert part.std(ddof=0) == pytest.approx(1.0)


def test_spearman_perfect():
    x = np.arange(50, dtype=float)
    r = spearman_ci(x, x * 2, n_boot=200)
    assert r["rho"] == pytest.approx(1.0)
    assert r["n"] == 50 and 0.9 <= r["ci_low"] <= r["ci_high"] <= 1.0


def test_spearman_drops_nan():
    x = np.array([1.0, 2.0, 3.0, np.nan, 5.0])
    y = np.array([1.0, 2.0, 3.0, 4.0, np.nan])
    assert spearman_ci(x, y, n_boot=50)["n"] == 3


def test_quintile_spread_sign():
    x = np.arange(500, dtype=float)
    r = quintile_spread(x, -x, n_boot=200)
    assert len(r["means"]) == 5
    assert r["diff"] < 0 and r["ci_high"] < 0


def test_bootstrap_deterministic():
    rng = np.random.default_rng(0)
    x, y = rng.normal(size=300), rng.normal(size=300)
    assert spearman_ci(x, y, n_boot=300) == spearman_ci(x, y, n_boot=300)
    assert quintile_spread(x, y, n_boot=300) == quintile_spread(x, y, n_boot=300)


def test_h2_recovers_coef():
    rng = np.random.default_rng(1)
    n = 500
    df = pd.DataFrame({"symbol": [f"S{i % 50}" for i in range(n)],
                       "year": rng.integers(2010, 2015, n),
                       "hedge_qa_z": rng.normal(size=n),
                       "r0": rng.normal(scale=0.05, size=n)})
    df["r_drift"] = -0.002 * df["hedge_qa_z"] + 0.1 * df["r0"] + rng.normal(scale=0.0005, size=n)
    r = h2_ols(df)
    assert abs(r["coef"] + 0.002) < 0.001
    assert r["n"] == n and r["n_firms"] == 50 and r["p"] < 0.05


@pytest.mark.parametrize("n", [0, 1, 4, 9])
def test_spearman_too_few_returns_status_not_error(n):
    x = np.arange(n, dtype=float)
    r = spearman_ci(x, x, n_boot=50)
    assert r["status"] == "too_few" and r["n"] == n
    assert r["rho"] is None and r["p"] is None


@pytest.mark.parametrize("n", [0, 3, 9])
def test_quintile_spread_too_few_returns_status_not_error(n):
    x = np.arange(n, dtype=float)
    r = quintile_spread(x, x, n_boot=50)
    assert r["status"] == "too_few" and r["n"] == n
    assert r["diff"] is None
