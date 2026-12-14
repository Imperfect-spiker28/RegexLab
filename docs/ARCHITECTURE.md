# RegexLab Architecture

## Source Modules

- `src/regexlab/__init__.py`
- `src/regexlab/cli.py`
- `src/regexlab/engine.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
