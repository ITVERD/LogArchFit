#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Build the application runtime tree in the builder image.
set -eu
runtime=/runtime
stdlib=/usr/local/lib/python3.13
mkdir -p "$runtime/etc" "$runtime/usr/local/bin" "$runtime$stdlib"
# The Alpine database travels with the actual installed OS packages.
cp /etc/alpine-release "$runtime/etc/"
cp -L /etc/os-release "$runtime/etc/"
apk --root "$runtime" --initdb --no-cache --no-scripts \
    --keys-dir /etc/apk/keys --repositories-file /etc/apk/repositories add musl zlib

cp /usr/local/bin/python3.13 "$runtime/usr/local/bin/"
cp /usr/local/lib/libpython3.13.so.1.0 "$runtime/usr/local/lib/"
# The CLI uses these platform extensions. In particular _sha2 supplies SHA-256.
mkdir -p "$runtime$stdlib/lib-dynload"
for module in _asyncio _bisect _blake2 _contextvars _csv _datetime _heapq _json _md5 _opcode \
              _pickle _posixshmem _posixsubprocess _queue _random _sha1 _sha2 _sha3 _socket \
              _struct array binascii fcntl math mmap resource select unicodedata zlib; do
    cp "$stdlib/lib-dynload/$module".cpython-*.so "$runtime$stdlib/lib-dynload/"
done
tar -C "$stdlib" --exclude='./lib-dynload' --exclude='./site-packages' --exclude='./ensurepip' \
    --exclude='./test' --exclude='./idlelib' --exclude='./tkinter' --exclude='./config-*' \
    --exclude='__pycache__' -cf /tmp/logarchfit-stdlib.tar .
tar -C "$runtime$stdlib" -xf /tmp/logarchfit-stdlib.tar
mkdir -p "$runtime/tmp"
chmod 1777 "$runtime/tmp"
test -f "$runtime$stdlib/LICENSE.txt"
