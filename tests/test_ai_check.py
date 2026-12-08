import pytest

from tone.ai_check import validate_tone

TEXT = ("Executive 1: We remain “cautious” about the second half — demand is soft.\n"
        "--- Q&A ---\nAnalyst 1: Why?\nExecutive 1: We don't want to speculate on that.")


def raw(**over):
    base = {"confidence_prepared": 6, "confidence_qa": 4, "guidance_direction": "maintained",
            "qa_defensiveness": 7,
            "evidence": [{"quote": "We don't want to speculate on that.", "what_it_shows": "dodging"}],
            "summary": "Management sounded careful."}
    base.update(over)
    return base


def test_valid_output_passes():
    clean, log = validate_tone(raw(), TEXT)
    assert clean["confidence_qa"] == 4 and clean["guidance_direction"] == "maintained"
    assert len(clean["evidence"]) == 1 and clean["dropped"] == [] and log == []


def test_quote_must_exist():
    clean, log = validate_tone(raw(evidence=[{"quote": "We will crush it.", "what_it_shows": "x"}]), TEXT)
    assert clean["evidence"] == [] and clean["dropped"] == ["We will crush it."]
    assert log and "not found" in log[0]


def test_curly_quotes_match():
    q = '"cautious" about the second half - demand is soft'
    clean, _ = validate_tone(raw(evidence=[{"quote": q, "what_it_shows": "x"}]), TEXT)
    assert len(clean["evidence"]) == 1


def test_quote_over_30_words_dropped():
    long_text = "Executive 1: " + " ".join(f"w{i}" for i in range(40))
    q = " ".join(f"w{i}" for i in range(31))
    clean, _ = validate_tone(raw(evidence=[{"quote": q, "what_it_shows": "x"}]), long_text)
    assert clean["evidence"] == [] and clean["dropped"] == ["w0 w1 w2 w3 w4 w5 w6 w7 …"]


def test_max_three_evidence():
    ev = [{"quote": "the second half - demand is soft", "what_it_shows": str(i)} for i in range(5)]
    clean, _ = validate_tone(raw(evidence=ev), TEXT)
    assert len(clean["evidence"]) == 3


def test_scores_clamped():
    clean, _ = validate_tone(raw(confidence_prepared=0, confidence_qa=14, qa_defensiveness="7.6"), TEXT)
    assert (clean["confidence_prepared"], clean["confidence_qa"], clean["qa_defensiveness"]) == (1, 10, 8)


def test_bad_guidance_label_becomes_unclear():
    clean, _ = validate_tone(raw(guidance_direction="up a lot"), TEXT)
    assert clean["guidance_direction"] == "unclear"


def test_missing_confidence_raises():
    bad = raw()
    del bad["confidence_qa"]
    with pytest.raises(ValueError):
        validate_tone(bad, TEXT)


def test_non_dict_evidence_item_dropped_not_crash():
    ev = ["just a string", {"quote": "the second half - demand is soft", "what_it_shows": "x"}]
    clean, _ = validate_tone(raw(evidence=ev), TEXT)
    assert len(clean["evidence"]) == 1


def test_evidence_not_a_list_is_ignored():
    clean, _ = validate_tone(raw(evidence="demand is soft"), TEXT)
    assert clean["evidence"] == []


def test_infinite_score_raises_value_error():
    with pytest.raises(ValueError):
        validate_tone(raw(confidence_qa=float("inf")), TEXT)


def test_quote_under_four_words_dropped():
    clean, _ = validate_tone(raw(evidence=[{"quote": "soft", "what_it_shows": "x"}]), TEXT)
    assert clean["evidence"] == []


def test_dropped_keeps_only_short_preview():
    long_q = " ".join(f"w{i}" for i in range(40))
    clean, _ = validate_tone(raw(evidence=[{"quote": long_q, "what_it_shows": "x"}]), TEXT)
    assert len(clean["dropped"]) == 1 and len(clean["dropped"][0].split()) <= 9


def test_summary_truncated_to_60_words():
    clean, _ = validate_tone(raw(summary="word " * 80), TEXT)
    assert len(clean["summary"].split()) == 60
