"""Pre-registered statistics (spec §7.5). Bootstraps use a fixed seed so results reproduce."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import spearmanr


def zscore_within_year(df: pd.DataFrame, col: str) -> pd.Series:
    g = df.groupby("year")[col]
    return (df[col] - g.transform("mean")) / g.transform(lambda s: s.std(ddof=0))


def _pairs(x, y) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    ok = ~(np.isnan(x) | np.isnan(y))
    return x[ok], y[ok]


MIN_N = 10  # below this a correlation or a 5-group split means nothing; report "too_few" instead of crashing


def spearman_ci(x, y, n_boot: int = 2000, seed: int = 2026) -> dict:
    x, y = _pairs(x, y)
    if len(x) < MIN_N:
        return {"status": "too_few", "rho": None, "p": None, "ci_low": None, "ci_high": None, "n": int(len(x))}
    rho, p = spearmanr(x, y)
    rng = np.random.default_rng(seed)
    boots = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a resample can be constant -> rho NaN, skipped by nanpercentile
        for _ in range(n_boot):
            i = rng.integers(0, len(x), len(x))
            boots.append(spearmanr(x[i], y[i])[0])
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"rho": float(rho), "p": float(p), "ci_low": float(lo), "ci_high": float(hi), "n": int(len(x))}


def _quintile_means(x: np.ndarray, y: np.ndarray) -> list[float]:
    q = pd.qcut(pd.Series(x).rank(method="first"), 5, labels=False)
    return [float(v) for v in pd.Series(y).groupby(q.values).mean().sort_index()]


def quintile_spread(x, y, n_boot: int = 2000, seed: int = 2026) -> dict:
    x, y = _pairs(x, y)
    if len(x) < MIN_N:
        return {"status": "too_few", "means": None, "diff": None, "ci_low": None, "ci_high": None,
                "n": int(len(x))}
    means = _quintile_means(x, y)
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n_boot):
        i = rng.integers(0, len(x), len(x))
        m = _quintile_means(x[i], y[i])
        diffs.append(m[-1] - m[0])
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {"means": means, "diff": means[-1] - means[0], "ci_low": float(lo), "ci_high": float(hi),
            "n": int(len(x))}


def h2_ols(df: pd.DataFrame) -> dict:
    d = df[["r_drift", "hedge_qa_z", "r0", "year", "symbol"]].dropna()
    fit = smf.ols("r_drift ~ hedge_qa_z + r0 + C(year)", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(d["symbol"])[0]})
    return {"coef": float(fit.params["hedge_qa_z"]), "se": float(fit.bse["hedge_qa_z"]),
            "t": float(fit.tvalues["hedge_qa_z"]), "p": float(fit.pvalues["hedge_qa_z"]),
            "n": int(len(d)), "n_firms": int(d["symbol"].nunique())}
