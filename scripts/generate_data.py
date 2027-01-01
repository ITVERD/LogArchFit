#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Create deterministic synthetic text and JSONL logs with fictitious identifiers."""
import argparse
import json
import random
from pathlib import Path

SERVICES = ("queue", "ledger", "routing", "batch", "worker", "catalog")
MESSAGES = ("read accepted", "write staged", "job complete", "upstream timeout", "cache expired")


def generate(path: Path, size: int, seed: int, structured: bool) -> None:
    randomizer = random.Random(seed)
    written = 0
    with path.open("xb") as stream:
        index = 0
        while written < size:
            service = SERVICES[(index // 997 + randomizer.randrange(len(SERVICES))) % len(SERVICES)]
            timestamp = f"2025-01-{index // 86400 % 28 + 1:02d}T12:{index // 60 % 60:02d}:{index % 60:02d}Z"
            request = f"{randomizer.getrandbits(96):024x}"
            message = MESSAGES[randomizer.randrange(len(MESSAGES))]
            elapsed = randomizer.randrange(1, 2000)
            code = 503 if message == "upstream timeout" else 200
            if structured:
                event = {"time": timestamp, "service": service, "request": request,
                         "message": message, "elapsed_ms": elapsed, "status": code,
                         "sequence": index, "region": f"test-region-{index // 512 % 8}"}
                line = json.dumps(event, separators=(",", ":"), ensure_ascii=True) + "\n"
            else:
                level = "WARN" if code == 503 else "INFO"
                line = f"{timestamp} {level} {service}[{index % 997}]: {message}, job={request} elapsed={elapsed}ms\n"
            written += stream.write(line.encode("ascii"))
            index += 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--mib", type=int, default=64)
    parser.add_argument("--seed", type=int, default=24)
    args = parser.parse_args()
    if not 1 <= args.mib <= 1024:
        parser.error("--mib must be between 1 and 1024")
    args.directory.mkdir(parents=True, exist_ok=True)
    generate(args.directory / "synthetic.jsonl", args.mib * 2**20, args.seed, structured=True)
    generate(args.directory / "synthetic.log", args.mib * 2**20, args.seed + 1, structured=False)


if __name__ == "__main__":
    main()
