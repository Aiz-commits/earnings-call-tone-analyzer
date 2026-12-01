from tone.clean import dedupe, drop_reason, word_count
from tone.split import SplitCall


def split_with(prep_words, qa_words):
    return SplitCall(prepared_mgmt=[("CEO", "word " * prep_words)],
                     qa_mgmt=[("CEO", "word " * qa_words)],
                     mgmt_speakers=["CEO"], first_speaker="CEO", qa_start=1)


def row(date="2020-07-30 17:00:00", length=20_000, row_index=0, symbol="ACME"):
    return {"row_index": row_index, "symbol": symbol, "date": date, "content": "x" * length}


def test_word_count():
    assert word_count(["We don't know.", "Two words"]) == 5


def test_keep_good_call():
    assert drop_reason(row(), split_with(500, 300)) is None


def test_out_of_window():
    assert drop_reason(row(date="2009-12-31 08:00:00"), split_with(500, 300)) == "out_of_window"
    assert drop_reason(row(date="2025-01-02 08:00:00"), split_with(500, 300)) == "out_of_window"
    assert drop_reason(row(date="2010-01-01 08:00:00"), split_with(500, 300)) is None
    assert drop_reason(row(date="2024-12-31 16:30:00"), split_with(500, 300)) is None


def test_too_short():
    assert drop_reason(row(length=19_999), split_with(500, 300)) == "too_short"


def test_no_qa():
    assert drop_reason(row(), None) == "no_qa"


def test_few_words():
    assert drop_reason(row(), split_with(499, 300)) == "few_prepared_words"
    assert drop_reason(row(), split_with(500, 299)) == "few_qa_words"


def test_dedupe_keeps_longest():
    rows = [row(length=100, row_index=0), row(length=300, row_index=1), row(length=300, row_index=2),
            row(length=50, row_index=3, symbol="OTHER")]
    kept = dedupe(rows)
    assert sorted(r["row_index"] for r in kept) == [1, 3]
