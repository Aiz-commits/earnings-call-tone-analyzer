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


def test_results_ready():
    import data
    assert data.results_ready({"H1": {}, "H2": {}, "quintiles": {}})
    assert not data.results_ready({})
    assert not data.results_ready({"H1": {}})


def test_unpriced_symbol_count_from_results():
    import data
    assert data.unpriced_symbol_count() == 81  # the number the Method page used to hard-code


def test_app_uses_width_not_deprecated_flag():
    for f in (ROOT / "app").rglob("*.py"):
        assert "use_container_width" not in f.read_text(encoding="utf-8"), f.name
