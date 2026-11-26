# RegexLab

Zero-dependency CLI regex tester, capture-group inspector, ReDoS risk checker, and batch JSON fixture runner.

## Features
- **Live Pattern Testing (`test`):** Inspect match spans, positional capture groups, and named groups (`?P<name>`).
- **ReDoS Heuristic Guard:** Warns on nested-quantifier and overlapping-alternation patterns prone to catastrophic backtracking.
- **Batch Regression Suites (`suite`):** Assert positive/negative inputs and expected capture groups from a JSON fixture in CI.
- **CI/CD Ready:** Structured `--json` output and deterministic pass/fail exit codes.

## Installation

```bash
pip install -e .
```

## Usage

```bash
regexlab test "(?P<user>\w+)@(?P<domain>[\w.]+)" --text "anwin@anwincm.dev"
regexlab suite examples/semver.json --json
```

## Tests

```bash
pip install -e ".[dev]"
pytest -v
```
