# SPDX-License-Identifier: Apache-2.0
"""LogArchFit's local, stdout-only command line."""
from __future__ import annotations

import argparse
import os
import platform
import sys
from pathlib import Path

from . import __version__
from .codecs import PROFILES
from .core import MODES, BenchmarkOptions, benchmark
from .decision import GOALS, DecisionOptions, recommend, write_decision_csv
from .policy import logrotate_stanza
from .reports import load_metrics, write_benchmark_csv, write_json
from .sampling import sample_file


def _formats(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--format", choices=("json", "csv"), default="json")


def _decision_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--goal", choices=GOALS, default="storage")
    parser.add_argument("--target-bytes", type=int)
    parser.add_argument("--max-wall-s", type=float)
    parser.add_argument("--max-cpu-s", type=float)
    parser.add_argument("--max-restore-s", type=float)
    parser.add_argument("--max-restore-cpu-s", type=float)
    parser.add_argument("--max-rss-mib", type=float)
    parser.add_argument("--daily-bytes", type=int)
    parser.add_argument("--retention-days", type=int)
    parser.add_argument("--price-per-gib-month", type=float)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="logarchfit", description="LogArchFit by ITVERD. Measure local log archive trade-offs.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    bench = commands.add_parser("benchmark", help="benchmark a regular file")
    bench.add_argument("file", type=Path)
    bench.add_argument("--sample-bytes", type=int, default=1024 * 1024)
    bench.add_argument("--windows", type=int, default=5)
    bench.add_argument("--profiles", nargs="+", choices=PROFILES, default=PROFILES)
    bench.add_argument("--repeats", type=int, default=5)
    bench.add_argument("--warmups", type=int, default=1)
    bench.add_argument("--seed", type=int, default=7)
    bench.add_argument("--mode", choices=MODES, default="memory")
    bench.add_argument("--timeout-s", type=float, default=30)
    bench.add_argument("--budget-s", type=float, default=180)
    _formats(bench)

    report = commands.add_parser("report", help="validate and export benchmark metrics")
    report.add_argument("file", type=Path)
    report.add_argument("--raw", action="store_true", help="export individual trials in CSV")
    _formats(report)

    decision = commands.add_parser("recommend", help="select a profile from benchmark JSON")
    decision.add_argument("file", type=Path)
    _decision_flags(decision)
    _formats(decision)

    policy = commands.add_parser("policy", help="print a review-only logrotate stanza")
    policy.add_argument("file", type=Path)
    policy.add_argument("--log-path", required=True, help="literal path under /var/log")
    policy.add_argument("--rotate", type=int, default=14)
    _decision_flags(policy)
    return parser


def _run(args: argparse.Namespace) -> int:
    if args.command == "benchmark":
        options = BenchmarkOptions(
            tuple(args.profiles), args.repeats, args.warmups, args.seed, args.mode, args.timeout_s, args.budget_s,
        )
        options.validate()
        report = benchmark(sample_file(args.file, args.sample_bytes, args.windows), options)
        if args.format == "csv":
            write_benchmark_csv(report, sys.stdout)
        else:
            write_json(report, sys.stdout)
        return 0 if all(row["status"] == "verified" for row in report["results"]) else 3

    report = load_metrics(args.file)
    if args.command == "report":
        if args.raw and args.format != "csv":
            raise ValueError("--raw requires CSV")
        if args.format == "csv":
            write_benchmark_csv(report, sys.stdout, args.raw)
        else:
            write_json(report, sys.stdout)
        return 0

    decision_options = DecisionOptions(**{key: getattr(args, key) for key in DecisionOptions.__dataclass_fields__})
    decision = recommend(report, decision_options)
    winner = decision["recommendation"]
    if args.command == "policy":
        if winner is None:
            print("No verified profile meets the constraints.", file=sys.stderr)
        elif winner.startswith("lz4:"):
            print("The selected profile has no logrotate template. Benchmark gzip and/or zstd profiles for policy.",
                  file=sys.stderr)
            return 2
        else:
            print(logrotate_stanza(winner, args.log_path, args.rotate), end="")
    elif args.format == "csv":
        write_decision_csv(decision, sys.stdout)
    else:
        write_json(decision, sys.stdout)
    return 0 if winner is not None else 4


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if platform.system() not in {"Linux", "Darwin"} or os.geteuid() == 0:
        print("Use an unprivileged user on Linux or macOS.", file=sys.stderr)
        return 2
    try:
        return _run(args)
    except BrokenPipeError:
        return 2
    except (OSError, ValueError, RuntimeError) as exc:
        # Operating system and parser messages can contain file paths or data.
        print(f"Analysis failed ({type(exc).__name__}); check the input and options.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
