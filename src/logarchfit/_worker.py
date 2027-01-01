# SPDX-License-Identifier: Apache-2.0
"""Internal child process. Accepts sample bytes and restores only its own archive."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import resource
import sys
import tempfile
from time import perf_counter_ns, process_time_ns
from typing import BinaryIO

from .codecs import load_codec
from .sampling import MAX_SAMPLE


def _write(file: BinaryIO, data: bytes) -> None:
    file.write(data)
    file.flush()
    os.fsync(file.fileno())
    file.seek(0)


def measure(profile: str, mode: str, data: bytes) -> dict[str, int | float | str]:
    codec = load_codec(profile)
    if mode == "file-io":
        with tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as archive_file, (
            tempfile.TemporaryFile()
        ) as destination:
            _write(source, data)
            start, cpu = perf_counter_ns(), process_time_ns()
            archive = codec.compress(source.read())
            _write(archive_file, archive)
            compress_cpu, compress_wall = process_time_ns() - cpu, perf_counter_ns() - start
            start, cpu = perf_counter_ns(), process_time_ns()
            restored = codec.restore(archive_file.read())
            _write(destination, restored)
            restore_cpu, restore_wall = process_time_ns() - cpu, perf_counter_ns() - start
            restored = destination.read()
    else:
        start, cpu = perf_counter_ns(), process_time_ns()
        archive = codec.compress(data)
        compress_cpu, compress_wall = process_time_ns() - cpu, perf_counter_ns() - start
        start, cpu = perf_counter_ns(), process_time_ns()
        restored = codec.restore(archive)
        restore_cpu, restore_wall = process_time_ns() - cpu, perf_counter_ns() - start

    if len(restored) != len(data) or hashlib.sha256(restored).digest() != hashlib.sha256(data).digest():
        raise ValueError("round-trip verification failed")
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "implementation": codec.implementation,
        "archive_bytes": len(archive),
        "compress_wall_s": compress_wall / 1e9,
        "compress_cpu_s": compress_cpu / 1e9,
        "restore_wall_s": restore_wall / 1e9,
        "restore_cpu_s": restore_cpu / 1e9,
        "peak_rss_bytes": peak_rss * (1 if platform.system() == "Darwin" else 1024),
    }


def main() -> int:
    profile, mode = sys.argv[1:]
    data = sys.stdin.buffer.read(MAX_SAMPLE + 1)
    if not data or len(data) > MAX_SAMPLE or mode not in {"memory", "file-io"}:
        return 2
    try:
        row = measure(profile, mode, data)
    except ImportError:
        return 3
    except (OSError, ValueError, RuntimeError):
        return 2
    print(json.dumps(row, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
