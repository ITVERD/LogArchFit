# SPDX-License-Identifier: Apache-2.0
"""Repeated, isolated measurements and descriptive statistics."""
from __future__ import annotations

import json
import math
import os
import platform
import random
import statistics

# The child has a fixed executable and module and allowlisted arguments.
import subprocess  # nosec B404
import sys
from dataclasses import dataclass
from time import monotonic
from typing import Any

from . import __version__
from .codecs import PROFILES
from .sampling import MAX_SAMPLE, Sample

SCHEMA = 1
MAX_REPEATS = 20
MODES = ("memory", "file-io")
METRICS = (
    "archive_bytes", "compress_wall_s", "compress_cpu_s", "restore_wall_s",
    "restore_cpu_s", "peak_rss_bytes",
)
FAILURES = ("unavailable", "worker-error", "trial-timeout", "budget-exhausted")


@dataclass(frozen=True)
class BenchmarkOptions:
    profiles: tuple[str, ...] = PROFILES
    repeats: int = 5
    warmups: int = 1
    seed: int = 7
    mode: str = "memory"
    timeout_s: float = 30
    budget_s: float = 180

    def validate(self) -> None:
        if not self.profiles or len(set(self.profiles)) != len(self.profiles):
            raise ValueError("choose distinct codec profiles")
        if any(profile not in PROFILES for profile in self.profiles) or self.mode not in MODES:
            raise ValueError("unknown profile or measurement mode")
        if not 1 <= self.repeats <= MAX_REPEATS or not 0 <= self.warmups <= 3:
            raise ValueError("invalid number of trials")
        if not 0 < self.timeout_s <= 120 or not 0 < self.budget_s <= 1800:
            raise ValueError("invalid timing limits")
        if not 0 <= self.seed <= 2**32 - 1:
            raise ValueError("invalid seed")


def _trial(data: bytes, profile: str, mode: str, timeout: float) -> tuple[str | None, dict[str, Any]]:
    try:
        result = subprocess.run(  # nosec B603
            [sys.executable, "-IB", "-m", "logarchfit._worker", profile, mode],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            env={"LC_ALL": "C"},
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "trial-timeout", {}
    if result.returncode:
        return ("unavailable" if result.returncode == 3 else "worker-error"), {}
    return None, json.loads(result.stdout)


def _distribution(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    return {
        "min": ordered[0], "median": statistics.median(ordered),
        "p95": ordered[math.ceil(0.95 * len(ordered)) - 1], "max": ordered[-1],
    }


def summarize(trials: list[dict[str, Any]], input_bytes: int) -> dict[str, dict[str, float]]:
    stats = {metric: _distribution([trial[metric] for trial in trials]) for metric in METRICS}
    stats["archive_fraction"] = _distribution([trial["archive_bytes"] / input_bytes for trial in trials])
    for phase in ("compress", "restore"):
        stats[f"{phase}_mib_s"] = _distribution([
            (input_bytes / 2**20) / trial[f"{phase}_wall_s"] for trial in trials
        ])
    return stats


def benchmark(sample: Sample, options: BenchmarkOptions = BenchmarkOptions()) -> dict[str, Any]:
    options.validate()
    if not 1 <= len(sample.data) <= MAX_SAMPLE:
        raise ValueError("invalid sample")
    failures: dict[str, str] = {}
    raw: dict[str, list[dict[str, Any]]] = {profile: [] for profile in options.profiles}
    versions: dict[str, str] = {}
    # Seeded scheduling is for reproducible measurements.
    rng = random.Random(options.seed)  # nosec B311
    deadline = monotonic() + options.budget_s
    order = []
    for index in range(options.warmups + options.repeats):
        profiles = list(options.profiles)
        rng.shuffle(profiles)
        actual_order: list[str] = []
        order.append(actual_order)
        for profile in profiles:
            if profile in failures:
                continue
            remaining = deadline - monotonic()
            if remaining <= 0:
                failures[profile] = "budget-exhausted"
                continue
            actual_order.append(profile)
            error, result = _trial(sample.data, profile, options.mode, min(remaining, options.timeout_s))
            if error:
                failures[profile] = error
                continue
            versions[profile] = result.pop("implementation")
            if index >= options.warmups:
                raw[profile].append(result)

    results = []
    for profile in options.profiles:
        trials = raw[profile]
        status = failures.get(profile, "verified")
        results.append({
            "profile": profile, "status": status, "implementation": versions.get(profile),
            "trials": trials, "summary": summarize(trials, len(sample.data)) if trials else {},
        })
    return {
        "schema_version": SCHEMA, "kind": "benchmark", "version": __version__,
        "environment": {
            "python": platform.python_version(), "os": platform.system(),
            "kernel": platform.release(), "architecture": platform.machine(),
            "logical_cpus": os.cpu_count(),
        },
        "sample": {
            "observed_bytes": sample.observed_bytes, "input_bytes": len(sample.data),
            "windows": [{"offset": offset, "length": length} for offset, length in sample.windows],
            "read_wall_s": sample.read_wall_s,
        },
        "settings": {
            "repeats": options.repeats, "warmups": options.warmups, "seed": options.seed,
            "mode": options.mode, "trial_timeout_s": options.timeout_s,
            "worker_budget_s": options.budget_s,
        },
        "trial_order": order, "results": results,
    }
