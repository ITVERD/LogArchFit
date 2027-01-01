# SPDX-License-Identifier: Apache-2.0
"""Validate portable benchmark metrics before computing or exporting anything."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, TextIO

from .codecs import PROFILES
from .core import FAILURES, MAX_REPEATS, METRICS, MODES, SCHEMA, summarize
from .sampling import MAX_SAMPLE, read_report

MAX_BYTES = 2**53 - 1
QUANTILES = ("min", "median", "p95", "max")
SUMMARY_METRICS = (*METRICS, "archive_fraction", "compress_mib_s", "restore_mib_s")


def _integer(value: Any, minimum: int, maximum: int) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("invalid report integer")
    return value


def _duration(value: Any, minimum: float) -> float:
    if type(value) not in (int, float) or not minimum <= value <= 3600:
        raise ValueError("invalid report timing")
    return float(value)


def load_metrics(path: Path) -> dict[str, Any]:
    """Accept only known schema values and rederive all aggregates from numeric trials."""
    try:
        payload = json.loads(read_report(path))
        if _integer(payload["schema_version"], SCHEMA, SCHEMA) != SCHEMA or payload["kind"] != "benchmark":
            raise ValueError("unsupported benchmark schema")
        observed = _integer(payload["sample"]["observed_bytes"], 1, MAX_BYTES)
        sampled = _integer(payload["sample"]["input_bytes"], 1, min(MAX_SAMPLE, observed))
        repeats = _integer(payload["settings"]["repeats"], 1, MAX_REPEATS)
        mode = payload["settings"]["mode"]
        if mode not in MODES or type(payload["results"]) is not list:
            raise ValueError("invalid benchmark settings")
        if not 1 <= len(payload["results"]) <= len(PROFILES):
            raise ValueError("invalid number of profiles")

        results = []
        seen = set()
        for row in payload["results"]:
            profile, status = row["profile"], row["status"]
            if profile not in PROFILES or profile in seen or status not in ("verified", *FAILURES):
                raise ValueError("invalid profile or status")
            seen.add(profile)
            raw = row["trials"]
            if type(raw) is not list or len(raw) > repeats or (status == "verified" and len(raw) != repeats):
                raise ValueError("invalid measurement count")
            trials = [{
                "archive_bytes": _integer(trial["archive_bytes"], 1, MAX_SAMPLE * 2),
                "peak_rss_bytes": _integer(trial["peak_rss_bytes"], 1, MAX_BYTES),
                "compress_wall_s": _duration(trial["compress_wall_s"], 1e-9),
                "restore_wall_s": _duration(trial["restore_wall_s"], 1e-9),
                "compress_cpu_s": _duration(trial["compress_cpu_s"], 0),
                "restore_cpu_s": _duration(trial["restore_cpu_s"], 0),
            } for trial in raw]
            results.append({
                "profile": profile, "status": status, "trials": trials,
                "summary": summarize(trials, sampled) if trials else {},
            })
    except (TypeError, KeyError, RecursionError) as exc:
        raise ValueError("invalid benchmark report") from exc
    return {
        "schema_version": SCHEMA, "kind": "benchmark", "results": results,
        "sample": {"observed_bytes": observed, "input_bytes": sampled},
        "settings": {"mode": mode, "repeats": repeats},
    }


def write_benchmark_csv(report: dict[str, Any], stream: TextIO, raw: bool = False) -> None:
    writer = csv.writer(stream, lineterminator="\n")
    columns = list(METRICS) if raw else [
        f"{metric}_{field}" for metric in SUMMARY_METRICS for field in QUANTILES
    ]
    metadata = ["profile", "status", "mode", "sample_bytes", "observed_bytes"]
    writer.writerow([*metadata, *(["trial"] if raw else ["trials"]), *columns])
    for result in report["results"]:
        prefix = [
            result["profile"], result["status"], report["settings"]["mode"],
            report["sample"]["input_bytes"], report["sample"]["observed_bytes"],
        ]
        if raw:
            for index, trial in enumerate(result["trials"], 1):
                writer.writerow([*prefix, index, *(trial[metric] for metric in METRICS)])
        else:
            summary = result["summary"]
            values = [summary.get(metric, {}).get(field) for metric in SUMMARY_METRICS for field in QUANTILES]
            writer.writerow([*prefix, len(result["trials"]), *values])


def write_json(payload: dict[str, Any], stream: TextIO) -> None:
    json.dump(payload, stream, indent=2, allow_nan=False)
    stream.write("\n")


def validate_limit(value: float | None) -> None:
    if value is not None and (not math.isfinite(value) or not 0 <= value <= MAX_BYTES):
        raise ValueError("limits and prices must be finite, nonnegative and within range")
