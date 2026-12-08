from analyzer import analyze, find_skills


def test_java_is_not_javascript():
    assert find_skills("I write JavaScript") == {"JavaScript"}


def test_matched_and_missing():
    r = analyze("Skills\nPython, Git.", "Need Python and Docker")
    assert r["matched"] == ["Python"]
    assert r["missing"] == ["Docker"]
    assert 0 <= r["score"] <= 100


def test_empty_input():
    assert analyze("", "")["score"] == 0
