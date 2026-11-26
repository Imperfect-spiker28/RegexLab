"""Core regex matching, capture-group extraction, and ReDoS heuristic analysis."""

from dataclasses import dataclass, field
import re
from typing import Any

# Common nested-quantifier patterns associated with catastrophic backtracking
_REDOS_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Nested quantifier (+/+ or */* inside group)", re.compile(r"\((?:[^()\\]|\\.)*[+*](?:[^()\\]|\\.)*\)[+*]")),
    ("Overlapping alternation with quantifier", re.compile(r"\((?:[^()\\]|\\.)*\|(?:[^()\\]|\\.)*\)[+*]")),
)


@dataclass
class MatchItem:
    span: tuple[int, int]
    text: str
    groups: tuple[str | None, ...]
    named_groups: dict[str, str | None]

    def to_dict(self) -> dict[str, Any]:
        return {
            "span": list(self.span),
            "text": self.text,
            "groups": list(self.groups),
            "named_groups": self.named_groups,
        }


@dataclass
class RegexReport:
    pattern: str
    flags: str
    valid: bool
    error: str | None = None
    redos_warnings: list[str] = field(default_factory=list)
    matches: list[MatchItem] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "pattern": self.pattern,
            "flags": self.flags,
            "valid": self.valid,
            "error": self.error,
            "redos_warnings": self.redos_warnings,
            "match_count": len(self.matches),
            "matches": [m.to_dict() for m in self.matches],
        }


def parse_flags(flag_str: str) -> int:
    """Convert compact flag letters (i, m, s, x) to re module flags."""
    mapping = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL, "x": re.VERBOSE}
    result = 0
    for ch in flag_str.lower():
        if ch not in mapping:
            raise ValueError(f"Unsupported regex flag: {ch!r}")
        result |= mapping[ch]
    return result


def check_redos_risk(pattern: str) -> list[str]:
    """Flag common nested-quantifier / backtracking constructs."""
    warnings: list[str] = []
    for label, pat in _REDOS_PATTERNS:
        if pat.search(pattern):
            warnings.append(label)
    return warnings


def evaluate_regex(pattern: str, text: str, flag_str: str = "") -> RegexReport:
    """Compile a regex, check ReDoS heuristics, and extract all matches with spans/groups."""
    try:
        flags = parse_flags(flag_str)
        compiled = re.compile(pattern, flags)
    except (re.error, ValueError) as exc:
        return RegexReport(pattern=pattern, flags=flag_str, valid=False, error=str(exc))

    matches = [
        MatchItem(
            span=m.span(),
            text=m.group(0),
            groups=m.groups(),
            named_groups=m.groupdict(),
        )
        for m in compiled.finditer(text)
    ]
    return RegexReport(
        pattern=pattern,
        flags=flag_str,
        valid=True,
        redos_warnings=check_redos_risk(pattern),
        matches=matches,
    )


def run_suite_cases(suite: dict[str, Any]) -> tuple[int, int, list[dict[str, Any]]]:
    """Run batch positive/negative assertion cases from a JSON suite."""
    pattern = str(suite["pattern"])
    flag_str = str(suite.get("flags", ""))
    flags = parse_flags(flag_str)
    compiled = re.compile(pattern, flags)

    results: list[dict[str, Any]] = []
    passed = 0
    cases = suite.get("cases", [])
    for idx, case in enumerate(cases):
        text = str(case["input"])
        expected_match = bool(case.get("should_match", True))
        m = compiled.search(text)
        actual_match = m is not None
        ok = actual_match == expected_match
        if ok and "expected_groups" in case and m is not None:
            ok = list(m.groups()) == list(case["expected_groups"])
        if ok:
            passed += 1
        results.append(
            {
                "index": idx,
                "name": case.get("name", f"case-{idx}"),
                "input": text,
                "expected_match": expected_match,
                "actual_match": actual_match,
                "passed": ok,
            }
        )
    return passed, len(cases), results
