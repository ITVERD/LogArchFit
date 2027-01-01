# SPDX-License-Identifier: Apache-2.0
import csv
import io
import json

import pytest

from logarchfit.cli import main
from logarchfit.core import summarize
from logarchfit.decision import DecisionOptions, recommend
from logarchfit.policy import logrotate_stanza
from logarchfit.reports import load_metrics


def _row(profile, archive, seconds, rss):
    raw = [{
        "archive_bytes": archive, "compress_wall_s": seconds, "compress_cpu_s": seconds,
        "restore_wall_s": seconds, "restore_cpu_s": seconds, "peak_rss_bytes": rss,
    }]
    return {"profile": profile, "status": "verified", "trials": raw, "summary": summarize(raw, 1000)}


@pytest.fixture
def report():
    return {
        "schema_version": 1, "kind": "benchmark",
        "sample": {"input_bytes": 1000, "observed_bytes": 10_000},
        "settings": {"mode": "memory", "repeats": 1},
        "results": [
            _row("gzip:6", 300, 2, 30_000_000),
            _row("zstd:3", 200, 1, 25_000_000),
            _row("lz4:0", 400, 0.5, 20_000_000),
            _row("gzip:1", 1100, 0.1, 20_000_000),
            {"profile": "zstd:9", "status": "unavailable", "trials": [], "summary": {}},
        ],
    }


def _write(tmp_path, report):
    path = tmp_path.resolve() / "bench.json"
    path.write_text(json.dumps(report), encoding="utf-8")
    return path


def test_tradeoff_and_baseline(report):
    decision = recommend(report, DecisionOptions(retention_days=30, daily_bytes=2**30, price_per_gib_month=0.1))
    assert decision["recommendation"] == "zstd:3"
    assert decision["pareto_frontier"] == ["zstd:3", "lz4:0"]
    assert decision["baseline"] == "gzip:6"
    assert decision["candidates"][1]["delta_vs_gzip_6"]["archive_bytes"] == -1000
    assert decision["candidates"][1]["retention"]["currency_units_per_month"]["median"] == pytest.approx(0.6)
    assert decision["candidates"][3]["rejected_by"] == ["no_storage_saving"]
    assert decision["candidates"][4]["rejected_by"] == ["unavailable"]
    assert recommend(report, DecisionOptions(goal="speed"))["recommendation"] == "lz4:0"
    assert recommend(report, DecisionOptions(goal="restore"))["recommendation"] == "lz4:0"
    assert recommend(report, DecisionOptions(max_cpu_s=5, max_restore_s=5))["recommendation"] == "lz4:0"
    assert recommend(report, DecisionOptions(max_rss_mib=1))["status"] == "no-fit"


@pytest.mark.parametrize("options", (
    DecisionOptions(max_wall_s=-1), DecisionOptions(max_cpu_s=float("nan")), DecisionOptions(max_rss_mib=float("inf")),
    DecisionOptions(target_bytes=0), DecisionOptions(goal="random"), DecisionOptions(daily_bytes=1),
    DecisionOptions(retention_days=0, daily_bytes=1), DecisionOptions(daily_bytes=0, retention_days=1),
    DecisionOptions(price_per_gib_month=1),
))
def test_invalid_constraints(report, options):
    with pytest.raises(ValueError):
        recommend(report, options)


@pytest.mark.parametrize("path", (
    "", "var/log/app.log", "/var/log/", "/var/log/../app.log", "/var/log/a b",
    "/var/log/abc\ninclude", "/var/log/a*", "/var/log/a{b}", '/var/log/"b"', "/var/log/a/../../x",
    "/var/log//b", "/var/log/a#b", "/var/log/a\\b",
))
def test_policy_rejects_nonliteral_paths(path):
    with pytest.raises(ValueError):
        logrotate_stanza("gzip:6", path, 12)


def test_policy_commands():
    gzip = logrotate_stanza("gzip:6", "/var/log/app.log", 12)
    zstd = logrotate_stanza("zstd:9", "/var/log/app/access.log", 5)
    assert "compressoptions -6\n" in gzip and "compressext .gz\n" in gzip
    assert "uncompresscmd /usr/bin/unzstd\n" in zstd and "compressoptions -9 -q -T1\n" in zstd
    assert "nocopytruncate\n" in zstd and "delaycompress\n" in zstd
    with pytest.raises(ValueError):
        logrotate_stanza("lz4:0", "/var/log/app.log", 12)
    with pytest.raises(ValueError):
        logrotate_stanza("gzip:6", "/var/log/app.log", 0)


def test_cli_end_to_end(tmp_path, capsys):
    parent = tmp_path.resolve()
    log = parent / "private-filename.log"
    log.write_bytes(b"SYNTHETIC_SECRET_MARKER\n" * 1000)
    assert main(["benchmark", str(log), "--repeats", "1", "--warmups", "0", "--profiles", "gzip:6"]) == 0
    captured = capsys.readouterr().out
    assert "SYNTHETIC_SECRET_MARKER" not in captured and str(log) not in captured
    report_path = _write(tmp_path, json.loads(captured))
    assert main(["recommend", str(report_path)]) == 0
    assert json.loads(capsys.readouterr().out)["recommendation"] == "gzip:6"
    assert main(["recommend", str(report_path), "--max-wall-s", "0", "--format", "csv"]) == 4
    assert next(csv.DictReader(io.StringIO(capsys.readouterr().out)))["rejected_by"] == "compress_wall_s"
    assert main(["report", str(report_path), "--format", "csv", "--raw"]) == 0
    assert next(csv.DictReader(io.StringIO(capsys.readouterr().out)))["trial"] == "1"
    assert main(["report", str(report_path), "--format", "csv"]) == 0
    assert "restore_wall_s_p95" in capsys.readouterr().out
    assert main(["report", str(report_path)]) == 0
    assert json.loads(capsys.readouterr().out)["kind"] == "benchmark"
    assert main(["policy", str(report_path), "--log-path", "/var/log/example.log"]) == 0
    assert "compressext .gz" in capsys.readouterr().out


def test_cli_errors_and_format(report, tmp_path, capsys):
    path = _write(tmp_path, report)
    assert main(["policy", str(path), "--log-path", "/var/log/a", "--goal", "speed"]) == 2
    assert not capsys.readouterr().out
    assert main(["policy", str(path), "--log-path", "/var/log/a", "--max-cpu-s", "0"]) == 4
    assert not capsys.readouterr().out
    assert main(["report", str(path), "--raw"]) == 2
    assert main(["benchmark", str(path), "--profiles", "gzip:6", "--repeats", "1", "--format", "csv"]) == 0
    assert "archive_bytes_median" in capsys.readouterr().out
    assert main(["benchmark", str(path), "--budget-s", "0.00000000001", "--repeats", "1"]) == 3
    assert json.loads(capsys.readouterr().out)["results"][0]["status"] == "budget-exhausted"


@pytest.mark.parametrize("method", ("schema", "kind", "profile", "duplicates", "count", "query", "number", "float"))
def test_invalid_reports(tmp_path, report, method):
    if method == "schema":
        report["schema_version"] = True
    elif method == "kind":
        report["kind"] = "policy"
    elif method == "profile":
        report["results"][0]["profile"] = "=run()"
    elif method == "duplicates":
        report["results"][1]["profile"] = report["results"][0]["profile"]
    elif method == "count":
        report["results"][0]["trials"] = []
    elif method == "query":
        report["results"] = ["=1+1"]
    elif method == "number":
        report["results"][0]["trials"][0]["archive_bytes"] = True
    elif method == "float":
        report["results"][0]["trials"][0]["compress_wall_s"] = float("nan")
    with pytest.raises(ValueError):
        load_metrics(_write(tmp_path, report))


def test_import_rederives_values_and_strips_untrusted_data(tmp_path, report, capsys):
    report["sample"]["private_path"] = "/synthetic-private-marker/access.log"
    report["results"][0]["summary"]["compress_wall_s"]["p95"] = float("nan")
    report["results"][0]["implementation"] = "=untrusted formula"
    path = _write(tmp_path, report)
    assert load_metrics(path)["results"][0]["summary"]["compress_wall_s"]["p95"] == 2
    assert main(["report", str(path)]) == 0
    captured = capsys.readouterr().out
    assert "synthetic-private-marker" not in captured and "untrusted formula" not in captured


def test_missing_path_is_redacted(tmp_path, capsys):
    path = tmp_path.resolve() / "pseudo-private"
    assert main(["benchmark", str(path)]) == 2
    assert "pseudo-private" not in capsys.readouterr().err
