import math

from tone.measures import measure_call
from tone.split import SplitCall

KEYS = {"call_id", "row_index", "symbol", "company_name", "call_dt", "year", "words_prep", "words_qa",
        "hedge_prep", "hedge_qa", "hedge_gap", "first_speaker_share", "hedge_prep_no_first",
        "hedge_qa_no_first"}
ROW = {"row_index": 7, "symbol": "ACME", "company_name": "Acme Corp.", "date": "2020-07-30 17:00:00",
       "content": "...", "turns": []}


def make_split():
    return SplitCall(
        prepared_mgmt=[("IR", "We may see uncertain demand " + "word " * 5), ("CEO", "word " * 10)],
        qa_mgmt=[("IR", "could could"), ("CEO", "word " * 18)],
        mgmt_speakers=["IR", "CEO"], first_speaker="IR", qa_start=2)


def test_measure_call_columns_and_values():
    m = measure_call(ROW, make_split(), ["may", "uncertain", "could"])
    assert set(m) == KEYS
    assert m["call_id"] == "ACME_2020-07-30"
    assert m["year"] == 2020 and m["row_index"] == 7
    assert m["words_prep"] == 20 and m["words_qa"] == 20
    assert m["hedge_prep"] == 100.0          # 2 hits / 20 words
    assert m["hedge_qa"] == 100.0            # 2 hits / 20 words
    assert m["hedge_gap"] == m["hedge_qa"] - m["hedge_prep"]
    assert m["first_speaker_share"] == 0.5
    assert not any(isinstance(v, str) and len(v) > 100 for v in m.values())


def test_no_first_differs_when_first_speaker_hedges():
    m = measure_call(ROW, make_split(), ["may", "uncertain", "could"])
    assert m["hedge_prep_no_first"] == 0.0 and m["hedge_qa_no_first"] == 0.0
    assert m["hedge_prep"] > m["hedge_prep_no_first"]


def test_no_first_nan_when_only_one_speaker():
    s = SplitCall(prepared_mgmt=[("CEO", "word word")], qa_mgmt=[("CEO", "word")],
                  mgmt_speakers=["CEO"], first_speaker="CEO", qa_start=1)
    m = measure_call(ROW, s, ["could"])
    assert math.isnan(m["hedge_prep_no_first"])
