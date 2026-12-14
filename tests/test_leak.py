from tone.leak import company_hit


def test_full_name_hits():
    assert company_hit("Caterpillar Inc.", "Caterpillar Inc.")


def test_short_name_part_hits():
    assert company_hit("I think it is Caterpillar", "Caterpillar Inc.")


def test_tiny_guess_does_not_hit():
    # "a" or "in" sits inside almost every company name; it must not count as naming the company.
    assert not company_hit("a", "Caterpillar Inc.")
    assert not company_hit("in", "Caterpillar Inc.")


def test_unknown_and_empty_do_not_hit():
    assert not company_hit("unknown", "Caterpillar Inc.")
    assert not company_hit("", "Caterpillar Inc.")
