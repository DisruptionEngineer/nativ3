#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python -m pytest nativ3-compiler/tests -q
python nativ3-verify-suite.py
python hardware/check_summary.py
