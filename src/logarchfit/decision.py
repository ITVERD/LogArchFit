# SPDX-License-Identifier: Apache-2.0
"""Apply constraints, compute the Pareto frontier and explain the choice."""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, TextIO

from .codecs import BASELINE
from .reports import MAX_BYTES, validate_limit

TIME_METRICS = ("compress_wall_s", "compress_cpu_s", "restore_wall_s", "restore_cpu_s")
DIMENSIONS = ("archive_bytes", *TIME_METRICS, "peak_rss_bytes")
GOALS = {"storage": "archive_bytes", "speed": "compress_wall_s", "restore": "restore_wall_s"}
GIB = 2**30


@dataclass(frozen=True)
class DecisionOptions:
    goal: str = "storage"
    target_bytes: int | None = None
    max_wall_s: float | None = None
    max_cpu_s: float | None = None
    max_restore_s: float | None = None
    max_restore_cpu_s: float | None = None
    max_rss_mib: float | None = None
    retention_days: int | None = None
    daily_bytes: int | None = None
    price_per_gib_month: float | None = None

    def limits(self) -> dict[str, float | None]:
        validate_limit(self.max_rss_mib)
        return {
            "compress_wall_s": self.max_wall_s, "compress_cpu_s": self.max_cpu_s,
            "restore_wall_s": self.max_restore_s, "restore_cpu_s": self.max_restore_cpu_s,
            "peak_rss_bytes": None if self.max_rss_mib is None else self.max_rss_mib * 2**20,
        }

    def validate(self, target: int) -> None:
        if self.goal not in GOALS or not 1 <= target <= MAX_BYTES:
            raise ValueError("invalid goal or target size")
        for value in (self.max_wall_s, self.max_cpu_s, self.max_restore_s, self.max_restore_cpu_s,
                      self.max_rss_mib, self.price_per_gib_month):
            validate_limit(value)
        if (self.daily_bytes is None) != (self.retention_days is None):
            raise ValueError("provide daily bytes and retention days together")
        if self.daily_bytes is not None and not 1 <= self.daily_bytes <= MAX_BYTES:
            raise ValueError("invalid daily byte volume")
        if self.retention_days is not None and not 1 <= self.retention_days <= 36500:
            raise ValueError("invalid retention duration")
        if self.price_per_gib_month is not None and self.daily_bytes is None:
            raise ValueError("a price requires daily bytes and retention days")


def _retention(options: DecisionOptions, fraction: dict[str, float]) -> dict[str, Any] | None:
    if options.daily_bytes is None or options.retention_days is None:
        return None
    uncompressed = options.daily_bytes * options.retention_days
    gib = {quantile: uncompressed * value / GIB for quantile, value in fraction.items()}
    price = options.price_per_gib_month
    return {
        "daily_input_bytes": options.daily_bytes, "days": options.retention_days,
        "uncompressed_gib": uncompressed / GIB, "archive_gib": gib,
        "currency_units_per_gib_month": price,
        "currency_units_per_month": None if price is None else {key: value * price for key, value in gib.items()},
    }


def _dominates(left: dict[str, Any], right: dict[str, Any]) -> bool:
    pairs = [(left["constraint_values"][key], right["constraint_values"][key]) for key in DIMENSIONS]
    return all(a <= b for a, b in pairs) and any(a < b for a, b in pairs)


def recommend(report: dict[str, Any], options: DecisionOptions = DecisionOptions()) -> dict[str, Any]:
    target = report["sample"]["observed_bytes"] if options.target_bytes is None else options.target_bytes
    options.validate(target)
    sampled = report["sample"]["input_bytes"]
    scale = target / sampled
    limits = options.limits()
    candidates = []
    for row in report["results"]:
        candidate: dict[str, Any] = {"profile": row["profile"], "status": row["status"]}
        if row["status"] != "verified":
            candidates.append({**candidate, "feasible": False, "rejected_by": [row["status"]]})
            continue
        stats = row["summary"]
        projected = {
            key: {quantile: value * scale for quantile, value in stats[key].items()}
            for key in TIME_METRICS
        }
        projected["archive_bytes"] = {
            quantile: math.ceil(Fraction(value) * target / sampled)
            for quantile, value in stats["archive_bytes"].items()
        }
        values = {key: projected[key]["p95"] for key in projected}
        values["peak_rss_bytes"] = stats["peak_rss_bytes"]["max"]
        reasons = [key for key, limit in limits.items() if limit is not None and values[key] > limit]
        if values["archive_bytes"] >= target:
            reasons.append("no_storage_saving")
        candidates.append({
            **candidate, "feasible": not reasons, "rejected_by": reasons,
            "constraint_values": values, "projected": projected,
            "sample_peak_rss_bytes": stats["peak_rss_bytes"],
            "retention": _retention(options, stats["archive_fraction"]),
        })
    eligible = [row for row in candidates if row["feasible"]]
    frontier = [row for row in eligible if not any(_dominates(other, row) for other in eligible)]
    primary = GOALS[options.goal]
    frontier.sort(key=lambda row: (
        row["constraint_values"][primary], row["constraint_values"]["archive_bytes"],
        row["constraint_values"]["compress_wall_s"], row["profile"],
    ))
    baseline = next((row for row in candidates if row["profile"] == BASELINE and row["status"] == "verified"), None)
    if baseline:
        for row in candidates:
            if row["status"] == "verified":
                row["delta_vs_gzip_6"] = {
                    key: row["constraint_values"][key] - baseline["constraint_values"][key] for key in DIMENSIONS
                }
    return {
        "kind": "recommendation", "schema_version": report["schema_version"],
        "mode": report["settings"]["mode"], "target_bytes": target, "goal": options.goal,
        "limits": limits, "baseline": BASELINE if baseline else None,
        "recommendation": frontier[0]["profile"] if frontier else None,
        "pareto_frontier": [row["profile"] for row in frontier],
        "status": "fit" if frontier else "no-fit", "candidates": candidates,
        "assumptions": [
            "Time, CPU seconds and archive bytes scale linearly from observed trials.",
            "The p95 is an empirical order statistic. The range measures repeat variation only.",
            "Peak RSS is the observed worker maximum for the sample size, with interpreter and buffers included.",
            "Storage is a steady state with constant daily input and the observed archive fraction.",
        ],
    }


def write_decision_csv(decision: dict[str, Any], stream: TextIO) -> None:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow([
        "profile", "status", "mode", "target_bytes", "feasible", "recommended", "pareto", "rejected_by",
        *(f"p95_{key}" for key in DIMENSIONS[:-1]), "sample_max_peak_rss_bytes",
        *(f"delta_vs_gzip_6_{key}" for key in DIMENSIONS),
        "archive_gib_p95", "currency_units_per_month_p95",
    ])
    for row in decision["candidates"]:
        values = row.get("constraint_values", {})
        delta = row.get("delta_vs_gzip_6", {})
        retention = row.get("retention") or {}
        writer.writerow([
            row["profile"], row["status"], decision["mode"], decision["target_bytes"], row["feasible"],
            row["profile"] == decision["recommendation"], row["profile"] in decision["pareto_frontier"],
            "|".join(row["rejected_by"]), *(values.get(key) for key in DIMENSIONS),
            *(delta.get(key) for key in DIMENSIONS), retention.get("archive_gib", {}).get("p95"),
            (retention.get("currency_units_per_month") or {}).get("p95"),
        ])
