# SPDX-License-Identifier: Apache-2.0
"""Render a review-only logrotate stanza with fixed commands and options."""
from __future__ import annotations

import re

from .codecs import PROFILES

SAFE_COMPONENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,62}", re.ASCII)


def logrotate_stanza(profile: str, log_path: str, rotate: int) -> str:
    pieces = log_path.split("/")
    if len(log_path) > 1024 or not log_path.startswith("/var/log/") or any(
        not SAFE_COMPONENT.fullmatch(piece) for piece in pieces[3:]
    ):
        raise ValueError("use a literal ASCII file path under /var/log")
    if not 1 <= rotate <= 365:
        raise ValueError("rotation count must be between 1 and 365")
    if profile not in PROFILES or profile.startswith("lz4:"):
        raise ValueError("policy supports verified gzip and Zstandard profiles")
    name, level = profile.split(":")
    if name == "gzip":
        compress, restore, extension, opts = "gzip", "gunzip", ".gz", f"-{level}"
    else:
        compress, restore, extension, opts = "zstd", "unzstd", ".zst", f"-{level} -q -T1"
    return (
        "# LogArchFit by ITVERD | review only\n"
        "# Verify executable paths, inherited settings and the application's log reopen behavior.\n"
        f"{log_path} {{\n"
        "    daily\n"
        f"    rotate {rotate}\n"
        "    missingok\n"
        "    notifempty\n"
        "    nocopytruncate\n"
        "    nocopy\n"
        "    norenamecopy\n"
        "    compress\n"
        "    delaycompress\n"
        f"    compresscmd /usr/bin/{compress}\n"
        f"    uncompresscmd /usr/bin/{restore}\n"
        f"    compressext {extension}\n"
        f"    compressoptions {opts}\n"
        "}\n"
    )
