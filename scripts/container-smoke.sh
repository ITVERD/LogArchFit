#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
image=${1:-logarchfit:0.1.0}
report=${2:-dist/container-smoke.json}
mkdir -p "$(dirname "$report")"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT HUP INT TERM
chmod 755 "$fixture"
fixture=$(cd "$fixture" && pwd -P)
awk -v lines="${CONTAINER_LINES:-1000}" 'BEGIN { for (i=0;i<lines;i++) print "synthetic fixture event" }' > "$fixture/input.log"
chmod 644 "$fixture/input.log"
shasum -a 256 "$fixture/input.log" > "$fixture/input.sha256"
platform=$(docker image inspect "$image" --format '{{.Os}}/{{.Architecture}}')

run() {
    docker run --rm --platform "$platform" --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges --pids-limit 64 --memory "${CONTAINER_MEMORY:-384m}" \
        --tmpfs /tmp:rw,noexec,nosuid,nodev,size=96m \
        --mount "type=bind,src=$fixture,dst=/data,readonly" "$image" "$@"
}

run benchmark /data/input.log --profiles gzip:6 zstd:3 lz4:0 --mode file-io \
    --sample-bytes "${CONTAINER_SAMPLE_BYTES:-1048576}" --repeats 1 --warmups 0 > "$report"
cp "$report" "$fixture/benchmark.json"
run report /data/benchmark.json --format csv > "$fixture/report.csv"
run recommend /data/benchmark.json > "$fixture/recommend.json"
run policy /data/benchmark.json --log-path /var/log/example.log > "$fixture/logrotate.conf"
shasum -a 256 -c "$fixture/input.sha256" > /dev/null
python3 - "$report" "$fixture" <<'PY'
import csv
import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text())
fixture = Path(sys.argv[2])
assert report["environment"]["os"] == "Linux"
assert len(report["results"]) == 3
assert all(row["status"] == "verified" for row in report["results"])
with (fixture / "report.csv").open(newline="") as stream:
    assert len(list(csv.DictReader(stream))) == 3
recommendation = json.loads((fixture / "recommend.json").read_text())["recommendation"]
assert recommendation in {"gzip:6", "zstd:3"}
assert "/var/log/example.log {" in (fixture / "logrotate.conf").read_text()
PY
