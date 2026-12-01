from tone.split import split_call


def T(speaker, text):
    return {"speaker": speaker, "text": text}


BASE = [
    T("Operator", "Good afternoon and welcome."),
    T("CEO", "We had a good quarter."),
    T("CFO", "Margins expanded."),
    T("Operator", "We will now begin the question-and-answer session."),
    T("Analyst", "What about pricing?"),
    T("CEO", "Pricing held up well."),
]


def test_qa_start_is_operator_question_turn():
    s = split_call(BASE)
    assert s.qa_start == 3
    assert s.mgmt_speakers == ["CEO", "CFO"]
    assert s.first_speaker == "CEO"
    assert s.prepared_mgmt == [("CEO", "We had a good quarter."), ("CFO", "Margins expanded.")]
    assert s.qa_mgmt == [("CEO", "Pricing held up well.")]


def test_operator_case_insensitive():
    turns = [T("OPERATOR", "Welcome."), T("CEO", "Hi."),
             T("operator", "Our first question comes from Bob."), T("Bob", "Hello?"), T("CEO", "Yes.")]
    s = split_call(turns)
    assert s.qa_start == 2
    assert s.mgmt_speakers == ["CEO"]


def test_operator_question_before_any_speaker_is_not_qa_start():
    turns = [T("Operator", "After the remarks there will be a question-and-answer session."),
             T("CEO", "Remarks."), T("Operator", "First question, please."), T("Ann", "Why?"), T("CEO", "Because.")]
    assert split_call(turns).qa_start == 2


def test_fallback_question_mark():
    turns = [T("CEO", "Prepared remarks."), T("CFO", "More remarks."),
             T("Analyst A", "How is demand?"), T("CEO", "Demand is fine.")]
    s = split_call(turns)
    assert s.qa_start == 2
    assert s.mgmt_speakers == ["CEO", "CFO"]
    assert s.qa_mgmt == [("CEO", "Demand is fine.")]


def test_no_qa_returns_none():
    turns = [T("Operator", "Welcome."), T("CEO", "Remarks only."), T("CFO", "Thanks.")]
    assert split_call(turns) is None


def test_empty_turns_returns_none():
    assert split_call([]) is None


def test_analyst_text_excluded():
    s = split_call(BASE)
    all_text = " ".join(t for _, t in s.prepared_mgmt + s.qa_mgmt)
    assert "pricing?" not in all_text
    assert "welcome" not in all_text.lower()
