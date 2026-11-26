"""Command-line interface for RegexLab."""

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .engine import evaluate_regex, run_suite_cases


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="regexlab",
        description="Test regular expressions, inspect capture groups, and check ReDoS risks.",
    )
    parser.add_argument("--version", action="version", version=f"regexlab {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    test_cmd = sub.add_parser("test", help="Test a regex against input text or a file")
    test_cmd.add_argument("pattern", help="Regular expression pattern")
    test_cmd.add_argument("--text", default=None, help="Input text to match against")
    test_cmd.add_argument("--file", type=Path, default=None, help="Read input text from file")
    test_cmd.add_argument("--flags", default="", help="Regex flags: i, m, s, x")
    test_cmd.add_argument("--json", action="store_true", help="Emit JSON output")

    suite_cmd = sub.add_parser("suite", help="Run positive/negative regex cases from JSON")
    suite_cmd.add_argument("suite_file", type=Path, help="Path to regex suite JSON file")
    suite_cmd.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "test":
        if args.file is not None:
            text = args.file.read_text(encoding="utf-8")
        elif args.text is not None:
            text = args.text
        else:
            print("Error: provide --text or --file", file=sys.stderr)
            return 1

        report = evaluate_regex(args.pattern, text, flag_str=args.flags)
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            if not report.valid:
                print(f"[INVALID] {report.error}", file=sys.stderr)
                return 1
            print(f"RegexLab v{__version__} — {len(report.matches)} match(es)")
            for warn in report.redos_warnings:
                print(f"  [WARN] ReDoS risk: {warn}")
            for i, m in enumerate(report.matches, start=1):
                print(f"  #{i} span={list(m.span)} match={m.text!r} groups={list(m.groups)}")
        return 0 if report.valid else 1

    if args.command == "suite":
        try:
            suite = json.loads(args.suite_file.read_text(encoding="utf-8"))
            passed, total, results = run_suite_cases(suite)
        except (OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
            print(f"Error running suite: {exc}", file=sys.stderr)
            return 1

        if args.json:
            print(json.dumps({"passed": passed, "total": total, "ok": passed == total, "results": results}, indent=2))
        else:
            print(f"RegexLab Suite — {passed}/{total} passed")
            for r in results:
                tag = "PASS" if r["passed"] else "FAIL"
                print(f"  [{tag}] {r['name']}: {r['input']!r}")
        return 0 if passed == total else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
