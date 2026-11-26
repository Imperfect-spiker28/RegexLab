from regexlab.engine import check_redos_risk, evaluate_regex, run_suite_cases


def test_extracts_matches_spans_and_named_groups() -> None:
    report = evaluate_regex(r"(?P<user>\w+)@(?P<domain>[\w.]+)", "Contact anwin@anwincm.dev or ops@kora.in", "i")
    assert report.valid is True
    assert len(report.matches) == 2
    assert report.matches[0].named_groups == {"user": "anwin", "domain": "anwincm.dev"}
    assert report.matches[1].named_groups == {"user": "ops", "domain": "kora.in"}


def test_flags_invalid_regex_and_redos_risk() -> None:
    bad = evaluate_regex(r"(unclosed", "abc")
    assert bad.valid is False
    assert bad.error is not None

    risky = check_redos_risk(r"(a+)+$")
    assert len(risky) == 1


def test_suite_cases_positive_negative_and_groups() -> None:
    suite = {
        "pattern": r"^v(\d+)\.(\d+)\.(\d+)$",
        "cases": [
            {"name": "valid", "input": "v1.2.3", "should_match": True, "expected_groups": ["1", "2", "3"]},
            {"name": "missing v", "input": "1.2.3", "should_match": False},
        ],
    }
    passed, total, _ = run_suite_cases(suite)
    assert passed == 2
    assert total == 2
