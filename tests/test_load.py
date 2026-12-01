from tone.load import call_id, iter_calls


def test_iter_calls_yields_all_rows(tiny_parquet):
    rows = list(iter_calls(tiny_parquet, batch_size=2))
    assert [r["row_index"] for r in rows] == [0, 1, 2]
    assert rows[0]["symbol"] == "ACME"
    assert rows[0]["company_name"] == "Acme Corp."
    assert rows[0]["date"] == "2020-07-30 17:00:00"
    assert rows[0]["turns"][1] == {"speaker": "Jane Doe", "text": "Revenue grew and we may see headwinds."}
    assert rows[1]["turns"] == []
    assert isinstance(rows[0]["content"], str)


def test_call_id():
    assert call_id("AAPL", "2020-07-30 17:00:00") == "AAPL_2020-07-30"
