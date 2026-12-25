from silent_frequency.continuity import validate_canon, validate_text

def test_canonical_timeline_is_consistent():
    assert validate_canon() == []

def test_observer_rule_is_enforced():
    findings = validate_text("The Observer attacks Ethan at 03:17.")
    assert any(item.code == "OBSERVER_RULE" for item in findings)
