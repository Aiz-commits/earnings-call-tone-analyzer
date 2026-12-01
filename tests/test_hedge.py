from pathlib import Path

from tone.hedge import count_hedges, hedge_rate, load_hedge_list, strip_boilerplate

ROOT = Path(__file__).resolve().parents[1]


def test_load_expands_variants(tmp_path):
    p = tmp_path / "w.txt"
    p.write_text("# comment\nheadwind(s)\ndecline(d)\n\nwe think\n", encoding="utf-8")
    assert sorted(load_hedge_list(p)) == ["decline", "declined", "headwind", "headwinds", "we think"]


def test_real_list_loads_40_to_80_terms():
    terms = load_hedge_list(ROOT / "config" / "hedge_words.txt")
    assert 40 <= len(terms) <= 80
    assert "may" in terms and "headwinds" in terms


def test_phrase_counted_once_not_its_words():
    assert count_hedges("Overall we think demand holds.", ["we think", "think"]) == 1


def test_whole_word_only():
    assert count_hedges("The mayor said it was risky.", ["may", "risk"]) == 0


def test_may_month_not_counted():
    terms = ["may", "uncertain"]
    assert count_hedges("In May we launched it.", terms) == 0
    assert count_hedges("We may see some pressure.", terms) == 1
    assert count_hedges("Uncertain times.", terms) == 1


def test_plural_variants(tmp_path):
    p = tmp_path / "w.txt"
    p.write_text("headwind(s)\n", encoding="utf-8")
    assert count_hedges("Two headwinds and one headwind.", load_hedge_list(p)) == 2


def test_boilerplate_removed():
    text = ("Today's remarks include forward-looking statements that may involve risks and uncertainties. "
            "Demand was strong.")
    assert strip_boilerplate(text) == "Demand was strong."
    assert count_hedges(strip_boilerplate(text), ["may", "risks", "uncertainties"]) == 0


def test_rate_per_1000():
    texts = ["could " + "word " * 199, "might " + "word " * 199]
    rate, words = hedge_rate(texts, ["could", "might"])
    assert words == 400
    assert rate == 5.0


def test_rate_empty():
    assert hedge_rate([], ["could"]) == (0.0, 0)
