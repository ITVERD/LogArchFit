#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
export PIP_NO_CACHE_DIR=1
export PIP_DISABLE_PIP_VERSION_CHECK=1
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-1798761600}
python_cmd=${PYTHON_CMD:-python3}
python_cmd=$("$python_cmd" -c 'import sys; print(sys.executable)')
version=$("$python_cmd" -c 'import runpy; print(runpy.run_path("src/logarchfit/__init__.py")["__version__"])')
expected_revision=${SOURCE_REVISION:-}
if [ -n "${GITHUB_REF_NAME:-}" ] && [ "${GITHUB_REF_TYPE:-}" = tag ]; then
    test "$GITHUB_REF_NAME" = "v$version"
fi
output=${DIST_DIR:-dist}
mkdir -p "$output"
temporary=$(mktemp -d)
trap 'rm -rf "$temporary"' EXIT HUP INT TERM
temporary=$(cd "$temporary" && pwd -P)
wheel=logarchfit-$version-py3-none-any.whl
sdist=logarchfit-$version.tar.gz
for attempt in first second; do
    "$python_cmd" -m build --no-isolation --outdir "$temporary/$attempt"
    "$python_cmd" scripts/normalize_sdist.py "$temporary/$attempt/$sdist"
done
cmp "$temporary/first/$wheel" "$temporary/second/$wheel"
cmp "$temporary/first/$sdist" "$temporary/second/$sdist"
"$python_cmd" -m twine check --strict "$temporary/first/$wheel" "$temporary/first/$sdist"
"$python_cmd" -m pip download --only-binary=:all: --no-deps --dest "$temporary/installer" \
    setuptools==84.2.1 pip==26.3.1
awk 'BEGIN { for (i=0;i<1000;i++) print "synthetic package smoke" }' > "$temporary/fixture.log"
for artifact in "$wheel" "$sdist"; do
    "$python_cmd" -m venv "$temporary/$artifact-venv"
    venv="$temporary/$artifact-venv/bin"
    "$venv/python" -m pip install --no-deps --no-index --find-links "$temporary/installer" "$temporary/first/$artifact"
    "$venv/logarchfit" --version
    "$venv/python" -m logarchfit --help > /dev/null
    "$venv/logarchfit" benchmark "$temporary/fixture.log" --profiles gzip:6 --warmups 0 --repeats 1 > "$temporary/bench.json"
    "$venv/logarchfit" recommend "$temporary/bench.json" > "$temporary/pick.json"
    "$venv/python" - "$temporary/pick.json" LICENSE third_party_licenses <<'PY'
from importlib.metadata import distribution
from pathlib import Path
import json
import sys

pick, license_path, third_party = map(Path, sys.argv[1:])
assert json.loads(pick.read_text())["recommendation"] == "gzip:6"
dist = distribution("logarchfit")
assert dist.metadata["License-Expression"] == "Apache-2.0"
license_files = {file.name: file.locate() for file in dist.files if "/licenses/" in str(file)}
assert license_files["LICENSE"].read_bytes() == license_path.read_bytes()
assert {"NOTICE", "THIRD_PARTY_NOTICES.md"} <= license_files.keys()
for notice in third_party.glob("*.txt"):
    assert license_files[notice.name].read_bytes() == notice.read_bytes()
PY
    PIPX_HOME="$temporary/$artifact-pipx" PIPX_BIN_DIR="$temporary/$artifact-bin" \
        PIPX_MAN_DIR="$temporary/$artifact-man" \
        "$python_cmd" -m pipx install --backend pip --python "$python_cmd" \
        --pip-args="--no-index --find-links=$temporary/installer" "$temporary/first/$artifact"
    test "$("$temporary/$artifact-bin/logarchfit" --version)" = "logarchfit $version"
    "$temporary/$artifact-bin/logarchfit" benchmark "$temporary/fixture.log" \
        --profiles gzip:6 --warmups 0 --repeats 1 > /dev/null
done
cp "$temporary/first/$wheel" "$temporary/first/$sdist" "$output/"
(cd "$output" && shasum -a 256 "$wheel" "$sdist" > SHA256SUMS)
if [ -n "$expected_revision" ]; then
    printf '%s\n' "$expected_revision" > "$output/SOURCE_COMMIT"
fi
