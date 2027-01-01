# SPDX-License-Identifier: Apache-2.0
"""Built-in codec profiles and library adapters."""
from __future__ import annotations

import gzip
import importlib
import importlib.metadata
import zlib
from dataclasses import dataclass
from typing import Callable

LEVELS = {"gzip": (1, 6, 9), "zstd": (1, 3, 9), "lz4": (0, 9)}
PROFILES = tuple(f"{name}:{level}" for name, levels in LEVELS.items() for level in levels)
BASELINE = "gzip:6"
CodecFn = Callable[[bytes], bytes]


@dataclass(frozen=True)
class Codec:
    compress: CodecFn
    restore: CodecFn
    implementation: str


def load_codec(profile: str) -> Codec:
    if profile not in PROFILES:
        raise ValueError("unknown codec profile")
    name, level_text = profile.split(":")
    level = int(level_text)
    if name == "gzip":
        def compress(data: bytes) -> bytes:
            return gzip.compress(data, compresslevel=level, mtime=0)

        return Codec(compress, gzip.decompress, f"stdlib gzip / zlib {zlib.ZLIB_RUNTIME_VERSION}")
    if name == "zstd":
        zstd = importlib.import_module("zstandard")
        zstd_compress = zstd.ZstdCompressor(level=level, threads=0).compress
        zstd_restore = zstd.ZstdDecompressor().decompress
        version = ".".join(map(str, zstd.ZSTD_VERSION))
        return Codec(
            zstd_compress, zstd_restore,
            f"zstandard {zstd.__version__} / Zstandard {version} ({zstd.backend})",
        )
    lz4 = importlib.import_module("lz4")
    frame = importlib.import_module("lz4.frame")

    def lz4_compress(data: bytes) -> bytes:
        return frame.compress(data, compression_level=level)

    version = importlib.metadata.version("lz4")
    return Codec(lz4_compress, frame.decompress, f"lz4 {version} / liblz4 {lz4.library_version_string()}")
