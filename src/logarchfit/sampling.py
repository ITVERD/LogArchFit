# SPDX-License-Identifier: Apache-2.0
"""Bounded snapshots of regular files, using the caller's OS permissions."""
from __future__ import annotations

import os
import stat
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

MAX_SAMPLE = 16 * 1024 * 1024
MAX_WINDOWS = 16


@dataclass(frozen=True)
class Sample:
    data: bytes
    observed_bytes: int
    windows: tuple[tuple[int, int], ...]
    read_wall_s: float


def _identity(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev, info.st_ino, info.st_mode, info.st_size,
        info.st_mtime_ns, info.st_ctime_ns,
    )


@contextmanager
def _open_regular(path: Path) -> Iterator[int]:
    absolute = path.absolute()
    if ".." in absolute.parts or not absolute.name:
        raise ValueError("use a regular file path without parent traversal")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    directory = os.open(absolute.anchor, directory_flags)
    try:
        for component in absolute.parts[1:-1]:
            child = os.open(component, directory_flags, dir_fd=directory)
            os.close(directory)
            directory = child
        entry = os.stat(absolute.name, dir_fd=directory, follow_symlinks=False)
        if not stat.S_ISREG(entry.st_mode):
            raise ValueError("input must be a regular file")
        file = os.open(absolute.name, file_flags, dir_fd=directory)
        try:
            if _identity(entry) != _identity(os.fstat(file)):
                raise ValueError("input changed during open")
            yield file
        finally:
            os.close(file)
    finally:
        os.close(directory)


def _windows(size: int, limit: int, count: int) -> tuple[tuple[int, int], ...]:
    if size <= limit:
        return ((0, size),)
    count = min(count, limit)
    if count == 1:
        return ((0, limit),)
    width, remainder = divmod(limit, count)
    gap, extra_gap = divmod(size - limit, count - 1)
    offset = 0
    windows = []
    for index in range(count):
        length = width + (index < remainder)
        windows.append((offset, length))
        offset += length + gap + (index < extra_gap)
    return tuple(windows)


def sample_file(path: Path, limit: int = 1024 * 1024, count: int = 5) -> Sample:
    from time import perf_counter

    if not 1 <= limit <= MAX_SAMPLE or not 1 <= count <= MAX_WINDOWS:
        raise ValueError("invalid sample size or window count")
    start = perf_counter()
    with _open_regular(path) as file:
        before = os.fstat(file)
        if before.st_size <= 0:
            raise ValueError("input is empty")
        windows = _windows(before.st_size, limit, count)
        chunks = [os.pread(file, length, offset) for offset, length in windows]
        if any(len(chunk) != length for chunk, (_, length) in zip(chunks, windows)):
            raise ValueError("input changed during sampling")
        with _open_regular(path) as current:
            if _identity(before) != _identity(os.fstat(current)):
                raise ValueError("input changed during sampling")
        if _identity(before) != _identity(os.fstat(file)):
            raise ValueError("input changed during sampling")
    return Sample(b"".join(chunks), before.st_size, windows, perf_counter() - start)


def read_report(path: Path, limit: int = 2 * 1024 * 1024) -> bytes:
    with _open_regular(path) as file:
        before = os.fstat(file)
        if not 0 < before.st_size <= limit:
            raise ValueError("invalid report size")
        with os.fdopen(os.dup(file), "rb") as stream:
            data = stream.read(limit + 1)
        if len(data) != before.st_size or _identity(before) != _identity(os.fstat(file)):
            raise ValueError("report changed during read")
        return data
