"""Step 07: compute returns and run the pre-registered tests H1-H4 (+ labelled exploratory extras).
Refuses to run unless config/preregistration.md is committed and matches WINDOW_MODE."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from tone.prices import day0, get_prices, shift
from tone.stats import h2_ols, quintile_spread, spearman_ci, zscore_within_year

WINDOW_MODE = "session"  # copied from config/preregistration.md (Task 6)
ALPHA = 0.05 / 3         # Bonferroni across H1-H3
MIN_AI = 150             # H3/H4 stay "pending" until the AI run is (nearly) complete
ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
CACHE = ROOT / "data" / "cache" / "prices"


def check_preregistration() -> None:
    pre = ROOT / "config" / "preregistration.md"
    log = subprocess.run(["git", "log", "--oneline", "--", str(pre)], cwd=ROOT, capture_output=True, text=True)
    if not log.stdout.strip():
        raise SystemExit("preregistration.md is not committed - refusing to compute returns")
    if f'WINDOW_MODE = "{WINDOW_MODE}"' not in pre.read_text(encoding="utf-8"):
        raise SystemExit("WINDOW_MODE does not match preregistration.md")


def ret(px: pd.Series, a, b) -> float | None:
    if a is None or b is None or a not in px.index or b not in px.index:
        return None
    return float(px.loc[b] / px.loc[a] - 1)


def windows(call_dt: str, cal: pd.DatetimeIndex) -> tuple:
    """(r0 start, r0 end, drift start, drift end, time_known) per the pre-registered rule."""
    d0, known = day0(call_dt, cal)
    if d0 is None:
        return None, None, None, None, known
    if WINDOW_MODE == "session" and known:
        return shift(d0, -1, cal), d0, shift(d0, 1, cal), shift(d0, 20, cal), known
    c, _ = day0(call_dt[:10], cal)  # call date (or next trading day)
    return shift(c, -1, cal), shift(c, 1, cal), shift(c, 2, cal), shift(c, 20, cal), known


def beta(px: pd.Series, spy: pd.Series, d0, cal) -> float | None:
    a, b = shift(d0, -250, cal), shift(d0, -11, cal)
    if a is None or b is None:
        return None
    s, m = px.loc[a:b].pct_change(), spy.loc[a:b].pct_change()
    d = pd.concat([s, m], axis=1, join="inner").dropna()
    if len(d) < 120:
        return None
    return float(np.cov(d.iloc[:, 0], d.iloc[:, 1])[0, 1] / d.iloc[:, 1].var())


def main() -> None:
    check_preregistration()
    m = pd.read_parquet(RES / "call_measures.parquet")
    cov = json.loads((RES / "price_coverage.json").read_text(encoding="utf-8"))
    m = m[~m["call_id"].isin(set(cov["unpriced_call_ids"]))].copy()
    spy = get_prices("SPY", CACHE)
    cal = spy.index
    r0s, drifts, knowns, r0_beta = [], [], [], []
    for sym, grp in m.groupby("symbol", sort=False):
        px = get_prices(sym, CACHE)
        for dt in grp["call_dt"]:
            a, b, c, d, known = windows(dt, cal)
            s0, m0 = ret(px, a, b), ret(spy, a, b)
            s1, m1 = ret(px, c, d), ret(spy, c, d)
            r0s.append(s0 - m0 if s0 is not None and m0 is not None else np.nan)
            drifts.append(s1 - m1 if s1 is not None and m1 is not None else np.nan)
            knowns.append(known)
            bt = beta(px, spy, b, cal) if b is not None else None
            r0_beta.append(s0 - bt * m0 if None not in (s0, m0, bt) else np.nan)
    m = m.loc[[i for _, g in m.groupby("symbol", sort=False) for i in g.index]]
    m["r0"], m["r_drift"], m["time_known"], m["r0_beta"] = r0s, drifts, knowns, r0_beta
    m["hedge_qa_z"] = zscore_within_year(m, "hedge_qa")
    m["hedge_qa_no_first_z"] = zscore_within_year(m, "hedge_qa_no_first")

    ai = []
    for f in sorted((RES / "ai").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        ai.append({"call_id": f.stem, "confidence_qa": j["confidence_qa"], "guidance": j["guidance_direction"]})
    a = pd.DataFrame(ai).merge(m, on="call_id", how="inner") if ai else pd.DataFrame()

    tests = {"window_mode": WINDOW_MODE, "alpha_bonferroni": ALPHA}
    h1 = spearman_ci(m["hedge_qa_z"], m["r0"])
    tests["H1"] = {**h1, "pass": h1["p"] < ALPHA}
    h2 = h2_ols(m)
    tests["H2"] = {**h2, "pass": h2["p"] < ALPHA}
    if len(a) >= MIN_AI:
        h3 = spearman_ci(a["confidence_qa"], a["r0"])
        tests["H3"] = {**h3, "pass": h3["p"] < ALPHA}
        tests["H4"] = spearman_ci(a["confidence_qa"], a["hedge_qa_z"])
    else:
        tests["H3"] = tests["H4"] = {"status": "pending", "n": int(len(a))}
    tests["quintiles"] = quintile_spread(m["hedge_qa_z"], m["r0"])
    nf = m.assign(hedge_qa_z=m["hedge_qa_no_first_z"])
    tests["exploratory"] = {
        "no_first_speaker": {"H1": spearman_ci(nf["hedge_qa_z"], nf["r0"]), "H2": h2_ols(nf)},
        "beta_adjusted_h1": spearman_ci(m["hedge_qa_z"], m["r0_beta"]),
        "gap_vs_r0": spearman_ci(m["hedge_gap"], m["r0"]),
        "guidance_mean_r0": ({k: {"mean_r0": float(g["r0"].mean()), "n": int(len(g))}
                              for k, g in a.groupby("guidance")} if len(a) else {}),
    }
    m.to_parquet(RES / "call_measures.parquet", index=False)
    (RES / "tests.json").write_text(json.dumps(tests, indent=2), encoding="utf-8")
    for k in ("H1", "H2", "H3", "H4"):
        if k in tests:
            t = tests[k]
            if t.get("status") == "pending":
                print(f"{k}: pending (AI readings so far: {t['n']})")
                continue
            stat = t.get("rho", t.get("coef"))
            print(f"{k}: stat={stat:.4f} p={t['p']:.4g} n={t['n']} pass={t.get('pass', '-')}")
    print("quintile mean R0:", [round(x, 4) for x in tests["quintiles"]["means"]])


if __name__ == "__main__":
    main()
