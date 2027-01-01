#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
workspace=${1:-workloads}
evidence=${2:-dist/benchmarks}
python_cmd=${PYTHON_CMD:-python3}
logarchfit_cmd=${LOGARCHFIT_CMD:-logarchfit}

"$python_cmd" scripts/generate_data.py "$workspace" --mib 64 --seed 24
mkdir -p "$evidence"
for dataset in jsonl log; do
    for mode in memory file-io; do
        base="$evidence/synthetic-$dataset-$mode"
        "$logarchfit_cmd" benchmark "$workspace/synthetic.$dataset" \
            --sample-bytes 16777216 --windows 7 --repeats 7 --warmups 1 --seed 2027 \
            --timeout-s 40 --budget-s 300 --mode "$mode" > "$base.json"
        "$logarchfit_cmd" report "$base.json" --format csv > "$base.csv"
        "$logarchfit_cmd" report "$base.json" --format csv --raw > "$base-trials.csv"
        "$logarchfit_cmd" recommend "$base.json" --daily-bytes 5368709120 \
            --retention-days 30 --price-per-gib-month 0.02 > "$base-decision.json"
    done
done
