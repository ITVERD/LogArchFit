#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
image=${1:-logarchfit-policy-check:local}
logarchfit_cmd=${LOGARCHFIT_CMD:-logarchfit}
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
scratch=$(cd "$scratch" && pwd -P)
chmod 755 "$scratch"
awk 'BEGIN { for (i=0;i<1000;i++) print "synthetic rotation fixture" }' > "$scratch/fixture.log"
for profile in gzip:6 zstd:3; do
    name=${profile%:*}
    "$logarchfit_cmd" benchmark "$scratch/fixture.log" --profiles "$profile" \
        --warmups 0 --repeats 1 > "$scratch/bench.json"
    "$logarchfit_cmd" policy "$scratch/bench.json" --log-path /var/log/logarchfit-policy/app.log \
        --rotate 4 > "$scratch/$name.conf"
done
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m \
    --tmpfs /var/log/logarchfit-policy:rw,noexec,nosuid,nodev,size=16m,mode=0755 \
    --mount "type=bind,src=$scratch,dst=/fixtures,readonly" "$image" sh -eu -c '
        logrotate --version | head -1
        zstd --version
        gzip --version | head -1
        for codec in gzip zstd; do
            log=/var/log/logarchfit-policy/app.log
            state=/tmp/${codec}.status
            cp "/fixtures/$codec.conf" /tmp/policy.conf
            logrotate -d -s "$state" /tmp/policy.conf 2>&1
            cp /fixtures/fixture.log "$log"
            logrotate -f -s "$state" /tmp/policy.conf
            test -f "$log.1"
            cp /fixtures/fixture.log "$log"
            logrotate -f -s "$state" /tmp/policy.conf
            case "$codec" in
                gzip) gzip -dc "$log.2.gz" > /tmp/restored ;;
                zstd) zstd -dc "$log.2.zst" > /tmp/restored ;;
            esac
            cmp /fixtures/fixture.log /tmp/restored
            rm -f "$log".*
            echo "Verified $codec: two rotations, delayed compression, byte-identical restoration"
        done
    '
