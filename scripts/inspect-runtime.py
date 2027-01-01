#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Record the actual packages and bundled codec versions in the application image."""
import hashlib
import importlib.metadata
import importlib.util
import json
import platform
from pathlib import Path

import lz4
import zstandard


def packages():
    database = Path("/lib/apk/db/installed").read_text()
    for entry in database.strip().split("\n\n"):
        fields = dict(line.split(":", 1) for line in entry.splitlines() if ":" in line)
        yield {
            "name": fields["P"], "version": fields["V"], "architecture": fields["A"],
            "license": fields["L"], "origin": fields["o"], "source_revision": fields["c"],
        }


inventory = list(packages())
assert {row["name"] for row in inventory} == {"musl", "zlib"}
assert not Path("/bin/busybox").exists()
assert not any(Path("/usr/lib").glob("libssl*"))
assert not any(Path("/usr/lib").glob("libcrypto*"))
assert importlib.util.find_spec("_ssl") is None
assert hashlib.sha256.__module__ == "_sha2"
print(json.dumps({
    "platform": platform.machine(), "python": platform.python_version(),
    "apk_packages": inventory,
    "native_codecs": [
        {
            "name": "lz4", "vendor": "lz4_project", "version": lz4.library_version_string(),
            "binding": "lz4", "binding_version": importlib.metadata.version("lz4"),
            "license": "BSD-2-Clause", "source": "https://github.com/lz4/lz4",
        }, {
            "name": "zstandard", "vendor": "facebook", "version": ".".join(map(str, zstandard.ZSTD_VERSION)),
            "binding": "zstandard", "binding_version": importlib.metadata.version("zstandard"),
            "license": "BSD-3-Clause", "source": "https://github.com/facebook/zstd",
        },
    ],
}, indent=2))
