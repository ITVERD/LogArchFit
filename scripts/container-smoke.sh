#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
image=${1:-logarchfit:0.1.0rc1}
report=${2:-dist/container-smoke.json}
mkdir -p "$(dirname "$report")"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT HUP INT TERM
chmod 755 "$fixture"
fixture=$(cd "$fixture" && pwd -P)
awk 'BEGIN { for (i=0;i<1000;i++) print "synthetic fixture event" }' > "$fixture/input.log"
chmod 644 "$fixture/input.log"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    --pids-limit 64 --memory 384m --tmpfs /tmp:rw,noexec,nosuid,nodev,size=96m \
    --mount "type=bind,src=$fixture,dst=/data,readonly" "$image" \
    benchmark /data/input.log --profiles gzip:6 zstd:3 lz4:0 --mode file-io --repeats 1 --warmups 0 > "$report"
python3 - "$report" <<'PY'
import json
import sys
from pathlib import Path
report = json.loads(Path(sys.argv[1]).read_text())
assert report["environment"]["os"] == "Linux"
assert len(report["results"]) == 3
assert all(row["status"] == "verified" for row in report["results"])
PY
