#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python3 -B tools/test_package.py
python3 -B tools/parse_status.py
python3 -B tools/match_board.py --test

python3 - <<'PY'
import csv, json, pathlib

root = pathlib.Path(".")
for p in sorted(root.glob("data/*.json")):
    json.loads(p.read_text(encoding="utf-8"))
for p in sorted(root.glob("data/*.csv")):
    with p.open(encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
        assert len(rows) == 31, (p, len(rows))
print("Verified JSON files and 30-row CSV schemas in data/")
PY
