#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python3 -B tools/test_package.py
python3 -B tools/parse_status.py
python3 -B tools/match_board.py --test
python3 -B tools/test_ota.py
python3 -B tools/test_findings.py
