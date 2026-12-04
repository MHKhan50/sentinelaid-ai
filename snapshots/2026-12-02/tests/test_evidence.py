from evidence import assess_source_metadata
def test_empty_metadata():
    assert assess_source_metadata()["percent"] == 0
def test_full_metadata():
    assert assess_source_metadata("UN","2026-12-02","https://example.org","UN")["percent"] == 100
def test_not_a_credibility_score():
    assert "does not establish" in assess_source_metadata()["note"]
