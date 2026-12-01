"""Step 05: validate every raw AI reading against the anonymised text it read."""
import json
from pathlib import Path

from tone.ai_check import validate_tone

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "data" / "ai_inputs"


def validate_dir(raw_dir: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    log: dict[str, list[str]] = {}
    failed: dict[str, str] = {}
    for f in sorted(raw_dir.glob("*.json")):
        cid = f.stem
        try:
            text = (INPUTS / f"{cid}.txt").read_text(encoding="utf-8")
            raw = json.loads(f.read_text(encoding="utf-8"))
            clean, msgs = validate_tone(raw, text)
        except (OSError, ValueError, TypeError, AttributeError) as e:
            failed[cid] = f"{type(e).__name__}: {e}"
            continue
        (out_dir / f"{cid}.json").write_text(json.dumps(clean, indent=2, ensure_ascii=False), encoding="utf-8")
        if msgs:
            log[cid] = msgs
    return {"validated": len(list(out_dir.glob("*.json"))), "failed": failed, "messages": log}


def main() -> None:
    res = ROOT / "results"
    report = {"main": validate_dir(res / "ai_raw", res / "ai")}
    if (res / "ai_repeat_raw").exists():
        report["repeat"] = validate_dir(res / "ai_repeat_raw", res / "ai_repeat")
    (res / "ai_validation_log.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    for k, v in report.items():
        print(k, "validated:", v["validated"], "failed:", len(v["failed"]),
              "calls with dropped quotes:", len(v["messages"]))


if __name__ == "__main__":
    main()
