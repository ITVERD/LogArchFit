#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
image=${1:-logarchfit:0.1.0rc1}
output=${2:-dist/audit}
syft=anchore/syft:v1.58.0@sha256:1be4f32a53fdf0e20751603b88a26853044648089a017cc5cad7f5778a9fda03
grype=anchore/grype:v0.124.0@sha256:4a04a5aa499cf7b31034a7a64adc098d642ab35b76535db878503dfacf8e9a77
mkdir -p "$output"
output=$(cd "$output" && pwd -P)
temporary=$(mktemp -d)
trap 'rm -rf "$temporary"' EXIT HUP INT TERM
temporary=$(cd "$temporary" && pwd -P)
docker save -o "$temporary/image.tar" "$image"
chmod a+r "$temporary/image.tar"
chmod 755 "$temporary"
docker run --rm --network none \
    --mount "type=bind,src=$temporary,dst=/scan,readonly" "$syft" \
    scan docker-archive:/scan/image.tar -q -o spdx-json > "$output/container.spdx.json"
docker run --rm --network none \
    --mount "type=bind,src=$temporary,dst=/scan,readonly" "$syft" \
    scan docker-archive:/scan/image.tar -q -o cyclonedx-json > "$output/container.cdx.json"
docker run --rm --mount "type=bind,src=$output,dst=/scan,readonly" "$grype" \
    sbom:/scan/container.cdx.json -o json --fail-on high > "$output/container-vulnerabilities.json"
