#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Normalize setuptools tar metadata and the gzip header of our source archive."""
import gzip
import os
import sys
import tarfile
from pathlib import Path


def normalize(path: Path, epoch: int) -> None:
    temporary = path.with_suffix(".tmp")
    with tarfile.open(path, "r:gz") as source, temporary.open("xb") as stream, (
        gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=epoch)
    ) as compressed, tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as destination:
        for member in sorted(source, key=lambda entry: entry.name):
            if not (member.isfile() or member.isdir()):
                raise ValueError(f"unexpected archive entry: {member.name}")
            member.uid = member.gid = 0
            member.uname = member.gname = "root"
            member.mtime = epoch
            member.pax_headers = {}
            member.mode = 0o755 if member.isdir() or member.mode & 0o111 else 0o644
            if member.isfile():
                data = source.extractfile(member)
                if data is None:
                    raise ValueError("archive file member has no content")
                with data:
                    destination.addfile(member, data)
            else:
                destination.addfile(member)
    temporary.replace(path)


if __name__ == "__main__":
    normalize(Path(sys.argv[1]), int(os.environ["SOURCE_DATE_EPOCH"]))
