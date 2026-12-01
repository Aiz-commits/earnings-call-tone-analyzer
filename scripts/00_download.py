"""Download the transcript parquet once (1.8 GB) to data/raw/. Skips if already complete."""
from pathlib import Path

import requests

URL = ("https://huggingface.co/datasets/kurry/sp500_earnings_transcripts/resolve/main/"
       "parquet_files/part-0.parquet")
SIZE = 1_824_805_388
DEST = Path(__file__).resolve().parents[1] / "data" / "raw" / "part-0.parquet"


def main() -> None:
    if DEST.exists() and DEST.stat().st_size == SIZE:
        print("already downloaded")
        return
    DEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = DEST.with_suffix(".part")
    with requests.get(URL, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    tmp.replace(DEST)
    size = DEST.stat().st_size
    print(f"downloaded {size} bytes", "OK" if size == SIZE else f"MISMATCH (expected {SIZE})")


if __name__ == "__main__":
    main()
