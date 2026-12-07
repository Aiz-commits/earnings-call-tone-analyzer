"""Step 06: leak check (could the AI name the company/year?) and consistency check (same call read twice)."""
import json
from pathlib import Path

import pandas as pd

from tone.anonymise import name_variants
from tone.stats import spearman_ci

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def company_hit(guess: str, company: str) -> bool:
    g = (guess or "").strip().lower()
    if not g or g == "unknown":
        return False
    return any(v.lower() in g or g in v.lower() for v in name_variants(company) if len(v) >= 3)


def main() -> None:
    sample = pd.read_csv(ROOT / "data" / "ai_sample.csv").set_index("call_id")
    leak_rows = []
    for f in sorted((RES / "ai_leak").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        s = sample.loc[f.stem]
        leak_rows.append({"call_id": f.stem,
                          "company_hit": company_hit(str(j.get("company", "")), s["company_name"]),
                          "year_hit": str(j.get("year", "")).strip() == str(s["call_dt"])[:4]})
    leak = pd.DataFrame(leak_rows)
    first, again = [], []
    for f in sorted((RES / "ai_repeat").glob("*.json")):
        orig = RES / "ai" / f.name
        if orig.exists():
            first.append(json.loads(orig.read_text(encoding="utf-8")))
            again.append(json.loads(f.read_text(encoding="utf-8")))
    out = {
        "leak": {"n": int(len(leak)),
                 "company_named_correctly": int(leak["company_hit"].sum()) if len(leak) else 0,
                 "year_named_correctly": int(leak["year_hit"].sum()) if len(leak) else 0,
                 "rows": leak_rows},
        "consistency": {
            "n": len(first),
            "confidence_qa": (spearman_ci([a["confidence_qa"] for a in first],
                                          [b["confidence_qa"] for b in again], n_boot=500)
                              if len(first) >= 5 else None),
            "same_guidance_share": (sum(a["guidance_direction"] == b["guidance_direction"]
                                        for a, b in zip(first, again)) / len(first) if first else None),
            "mean_abs_diff_confidence_qa": (sum(abs(a["confidence_qa"] - b["confidence_qa"])
                                                for a, b in zip(first, again)) / len(first) if first else None),
        },
        "ai_failed": json.loads((RES / "ai_validation_log.json").read_text(encoding="utf-8"))["main"]["failed"]
        if (RES / "ai_validation_log.json").exists() else {},
    }
    (RES / "ai_checks.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "leak"} | {"leak_n": out["leak"]["n"],
                     "leak_company": out["leak"]["company_named_correctly"],
                     "leak_year": out["leak"]["year_named_correctly"]}, indent=2, default=str))


if __name__ == "__main__":
    main()
