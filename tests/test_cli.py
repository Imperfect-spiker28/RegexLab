import json
from pathlib import Path

from regexlab.cli import main


def test_cli_test_json_output(capsys) -> None:
    code = main(["test", r"(\d+)-(\w+)", "--text", "item 42-ok", "--json"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["valid"] is True
    assert payload["match_count"] == 1
    assert payload["matches"][0]["groups"] == ["42", "ok"]


def test_cli_suite_pass_and_fail(tmp_path: Path) -> None:
    suite_file = tmp_path / "suite.json"
    suite_file.write_text(
        json.dumps({"pattern": r"^\d+$", "cases": [{"input": "123", "should_match": True}]}),
        encoding="utf-8",
    )
    assert main(["suite", str(suite_file)]) == 0

    suite_file.write_text(
        json.dumps({"pattern": r"^\d+$", "cases": [{"input": "abc", "should_match": True}]}),
        encoding="utf-8",
    )
    assert main(["suite", str(suite_file)]) == 1
