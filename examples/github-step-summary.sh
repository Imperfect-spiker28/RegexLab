#!/usr/bin/env bash
echo '### RegexLab Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
