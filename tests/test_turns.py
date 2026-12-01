from tone.split import split_call
from tone.turns import normalise_turns


def T(speaker, text):
    return {"speaker": speaker, "text": text}


def test_header_turns_dropped():
    turns = [T("Executives", "Alicia Rodriguez - VP, IR Mike McMullen - CEO"),
             T("Analysts", "Derik de Bruin - BofA"),
             T("Operator", "Welcome. After the remarks there will be a question-and-answer session."),
             T("Alicia Rodriguez", "Thank you.")]
    out = normalise_turns(turns)
    assert [t["speaker"] for t in out] == ["Operator", "Alicia Rodriguez"]


def test_company_suffix_removed_from_speaker():
    out = normalise_turns([T("Alicia Rodriguez - Agilent Technologies,", "Hi."), T("Derik de Bruin", "Q?")])
    assert out[0]["speaker"] == "Alicia Rodriguez"
    assert out[1]["speaker"] == "Derik de Bruin"


def test_sentence_fragment_label_merged_into_previous_speaker():
    turns = [T("Michael McMullen", "Thanks, Alicia."),
             T("Let me close out my portion of the call ", "We committed to outgrow the market."),
             T("Our focus on operational excellence cont", "could Agilent make the adjustments?"),
             T("Didier Hirsch", "Thank you, Mike.")]
    out = normalise_turns(turns)
    assert [t["speaker"] for t in out] == ["Michael McMullen", "Didier Hirsch"]
    assert "We committed to outgrow the market." in out[0]["text"]
    assert out[0]["text"].startswith("Thanks, Alicia.")


def test_normal_names_kept():
    names = ["Tim Cook", "Mary T. Barra", "Jean-Pierre Garnier", "O'Brien", "Operator", "Unidentified Analyst",
             "Ludwig van Beethoven", "Mark J. Smith Jr."]
    out = normalise_turns([T(n, "x") for n in names])
    assert [t["speaker"] for t in out] == names


def test_split_handles_old_format():
    turns = [T("Executives", "Alicia Rodriguez - VP Mike McMullen - CEO"),
             T("Analysts", "Derik de Bruin - BofA"),
             T("Operator", "Welcome. After the remarks there will be a question-and-answer session."),
             T("Alicia Rodriguez - Agilent Technologies,", "Thank you."),
             T("Mike McMullen - Agilent Technologies,", "Strong quarter."),
             T("Operator", "Our first question comes from Derik."),
             T("Derik de Bruin - BofA", "Margins?"),
             T("Mike McMullen - Agilent Technologies,", "Up.")]
    s = split_call(normalise_turns(turns))
    assert s.qa_start == 3
    assert s.mgmt_speakers == ["Alicia Rodriguez", "Mike McMullen"]
    assert s.qa_mgmt == [("Mike McMullen", "Up.")]
