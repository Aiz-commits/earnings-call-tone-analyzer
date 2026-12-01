import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

pytestmark = pytest.mark.skipif(not (ROOT / "results" / "tests.json").exists(),
                                reason="results not built yet")


def test_app_loaders_read_results():
    import data
    m = data.load_measures()
    assert len(m) > 1000
    assert not {"content", "text", "transcript"} & set(m.columns)
    assert data.load_tests()["H1"]["n"] > 1000
    assert data.load_funnel()["kept"] > 0
    calls = data.list_ai_calls()
    assert calls and set(data.load_ai(calls[0])) >= {"confidence_qa", "evidence", "summary"}
    assert isinstance(data.load_ai_checks(), dict)
    assert len(data.load_hedge_words()) >= 40
