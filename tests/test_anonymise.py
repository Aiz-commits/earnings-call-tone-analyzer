from tone.anonymise import anonymise, name_variants
from tone.split import split_call


def T(speaker, text):
    return {"speaker": speaker, "text": text}


def run(turns, company="Apple Inc.", symbol="AAPL"):
    return anonymise(turns, split_call(turns), company, symbol)


BASE = [
    T("Operator", "Welcome to the Apple Inc. fiscal 2021 call."),
    T("Tim Cook", "Apple had a record March 2020 quarter."),
    T("Operator", "We will now take your first question."),
    T("Jane Smith", "Tim, can you discuss iPhone? Thanks Tim Cook."),
    T("Tim Cook", "Sure, Jane."),
]


def test_name_variants():
    assert set(name_variants("Apple Inc.")) == {"Apple Inc.", "Apple"}
    assert "Coca-Cola" in name_variants("The Coca-Cola Company")
    assert "General" not in name_variants("General Motors Company")


def test_company_names_replaced():
    out = run(BASE)
    assert "Apple" not in out
    assert "the Company" in out


def test_roles_assigned():
    lines = run(BASE).splitlines()
    assert lines[0].startswith("Operator: ")
    assert lines[1].startswith("Executive 1: ")
    assert any(l.startswith("Analyst 1: ") for l in lines)


def test_speaker_names_replaced_everywhere():
    out = run(BASE)
    assert "Tim" not in out and "Cook" not in out and "Jane" not in out
    assert "Executive 1, can you discuss" in out


def test_years_and_month_dates_masked():
    out = run(BASE)
    assert "fiscal [DATE]" in out
    assert "record [DATE] quarter" in out
    assert "2020" not in out and "2021" not in out


def test_ticker_word_safe():
    turns = [T("CEO", "This is a strong quarter for KeyCorp, NYSE: KEY, and KEY shares. A key driver."),
             T("Operator", "First question please."), T("Ann", "Why?"), T("CEO", "Because.")]
    out = anonymise(turns, split_call(turns), "KeyCorp", "KEY")
    assert "a strong quarter" in out
    assert "A key driver" in out
    assert "NYSE: [TICKER]" in out
    assert "[TICKER] shares" in out
    turns_a = [T("CEO", "We had a good year, NYSE: A."), T("Operator", "First question."),
               T("Ann", "Why?"), T("CEO", "Because.")]
    out_a = anonymise(turns_a, split_call(turns_a), "Agilent Technologies, Inc.", "A")
    assert "We had a good year" in out_a and "NYSE: [TICKER]" in out_a


def test_websites_masked():
    turns = [T("CEO", "See investors.adp.com and www.example.org/ir for details."),
             T("Operator", "First question."), T("Ann", "Why?"), T("CEO", "Because.")]
    out = anonymise(turns, split_call(turns), "Automatic Data Processing, Inc.", "ADP")
    assert "adp" not in out.lower() and "example" not in out
    assert out.count("[WEBSITE]") == 2


def test_empty_speaker_name_does_not_corrupt_text():
    turns = [T("CEO Person", "Strong quarter."), T("Operator", "First question."),
             T("", "Can you comment on margins?"), T("CEO Person", "Margins rose.")]
    out = anonymise(turns, split_call(turns), "Acme Corp.", "ACME")
    assert "Can you comment on margins?" in out
    assert len(out) < 300


def test_qa_marker_present():
    lines = run(BASE).splitlines()
    assert lines.index("--- Q&A ---") == 2
