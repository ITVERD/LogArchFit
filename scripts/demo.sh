#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
output=${1:-workloads/demo}
python_cmd=${PYTHON_CMD:-python3}
logarchfit_cmd=${LOGARCHFIT_CMD:-logarchfit}

"$python_cmd" scripts/generate_data.py "$output" --mib 4 --seed 24
"$logarchfit_cmd" benchmark "$output/synthetic.jsonl" --profiles gzip:6 zstd:3 lz4:0 \
    --sample-bytes 1048576 --windows 4 --warmups 1 --repeats 3 > "$output/benchmark.json"
"$logarchfit_cmd" report "$output/benchmark.json" --format csv > "$output/metrics.csv"
"$logarchfit_cmd" recommend "$output/benchmark.json" --max-rss-mib 96 --goal storage \
    --daily-bytes 5368709120 --retention-days 30 > "$output/decision.json"
"$logarchfit_cmd" benchmark "$output/synthetic.log" --profiles gzip:6 zstd:3 \
    --warmups 1 --repeats 3 > "$output/rotation-benchmark.json"
"$logarchfit_cmd" policy "$output/rotation-benchmark.json" \
    --log-path /var/log/example/app.log --rotate 14 > "$output/logrotate.conf"
"$python_cmd" - "$output" <<'PY'
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])
bench = json.loads((directory / "benchmark.json").read_text())
pick = json.loads((directory / "decision.json").read_text())
print(f"Sample: {bench['sample']['input_bytes']:,} bytes")
for row in bench["results"]:
    print(f"{row['profile']:<7} {row['summary']['archive_bytes']['median']:>9,.0f} archive bytes")
print(f"Selected: {pick['recommendation']}")
print(f"Reports and review-only logrotate policy: {directory}")
PY
