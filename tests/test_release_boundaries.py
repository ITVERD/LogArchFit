# SPDX-License-Identifier: Apache-2.0
import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import pytest

from logarchfit.cli import main
from logarchfit.core import BenchmarkOptions, benchmark, summarize
from logarchfit.decision import DecisionOptions, recommend
from logarchfit.reports import MAX_BYTES
from logarchfit.sampling import MAX_SAMPLE, sample_file


def test_large_sparse_log_is_sampled_in_bounds(tmp_path):
    path = tmp_path.resolve() / "large.log"
    size = 3 * 2**30 + 19
    with path.open("wb") as stream:
        stream.write(b"first")
        stream.seek(size - 4)
        stream.write(b"last")
    before = path.stat()
    sample = sample_file(path, MAX_SAMPLE, 16)
    assert sample.observed_bytes == size
    assert len(sample.data) == MAX_SAMPLE
    assert len(sample.windows) == 16
    assert sample.data.startswith(b"first") and sample.data.endswith(b"last")
    assert sample.windows[-1][0] + sample.windows[-1][1] == size
    after = path.stat()
    assert (after.st_size, after.st_mtime_ns, after.st_ctime_ns) == (
        before.st_size, before.st_mtime_ns, before.st_ctime_ns,
    )


def test_os_denies_unreadable_log(tmp_path, capsys):
    path = tmp_path.resolve() / "unreadable.log"
    path.write_bytes(b"fixture")
    path.chmod(0)
    try:
        assert os.geteuid() != 0
        with pytest.raises(PermissionError):
            sample_file(path)
        assert main(["benchmark", str(path)]) == 2
        captured = capsys.readouterr()
        assert not captured.out and "PermissionError" in captured.err
        assert str(path) not in captured.err
    finally:
        path.chmod(0o600)


def test_open_detects_path_replacement(tmp_path, monkeypatch):
    folder = tmp_path.resolve()
    path = folder / "rotating.log"
    replacement = folder / "new.log"
    path.write_bytes(b"original")
    replacement.write_bytes(b"replacement")
    open_file = os.open

    def replace_before_open(name, flags, *args, **kwargs):
        if name == path.name and kwargs.get("dir_fd") is not None:
            replacement.replace(path)
        return open_file(name, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", replace_before_open)
    with pytest.raises(ValueError, match="changed during open"):
        sample_file(path)


def test_simultaneous_benchmarks_keep_binary_log_unchanged(tmp_path):
    path = tmp_path.resolve() / "binary.log"
    path.write_bytes(b"\x00\xff invalid UTF-8 \x80\n" * 2048)
    path.chmod(0o444)
    before = path.stat()
    digest = hashlib.sha256(path.read_bytes()).digest()

    def run(mode):
        options = BenchmarkOptions(("gzip:6",), repeats=1, warmups=0, mode=mode)
        return benchmark(sample_file(path), options)["results"][0]["status"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(run, ("memory", "file-io"))) == ["verified", "verified"]
    after = path.stat()
    assert hashlib.sha256(path.read_bytes()).digest() == digest
    assert (after.st_size, after.st_mode, after.st_mtime_ns, after.st_ctime_ns) == (
        before.st_size, before.st_mode, before.st_mtime_ns, before.st_ctime_ns,
    )


def test_cli_times_out_real_worker(tmp_path, capsys):
    import json

    path = tmp_path.resolve() / "input.log"
    path.write_bytes(b"marker\n" * 2048)
    assert main([
        "benchmark", str(path), "--profiles", "gzip:9",
        "--repeats", "1", "--warmups", "0", "--timeout-s", "0.000001",
    ]) == 3
    assert json.loads(capsys.readouterr().out)["results"][0]["status"] == "trial-timeout"


@pytest.mark.parametrize("data", (b"", b"{invalid", b"\xff", b"[" * 10000))
def test_corrupt_reports_rejected_without_stdout(tmp_path, capsys, data):
    path = tmp_path.resolve() / "report.json"
    path.write_bytes(data)
    assert main(["report", str(path)]) == 2
    captured = capsys.readouterr()
    assert not captured.out and "Analysis failed" in captured.err


@pytest.mark.parametrize(("system", "rss_multiplier"), (("Darwin", 1), ("Linux", 1024)))
def test_measurement_units(monkeypatch, system, rss_multiplier):
    from types import SimpleNamespace

    from logarchfit import _worker

    wall = iter((0, 500_000_000, 1_000_000_000, 1_250_000_000))
    cpu = iter((0, 400_000_000, 450_000_000, 550_000_000))
    monkeypatch.setattr(_worker, "perf_counter_ns", lambda: next(wall))
    monkeypatch.setattr(_worker, "process_time_ns", lambda: next(cpu))
    monkeypatch.setattr(_worker.resource, "getrusage", lambda _: SimpleNamespace(ru_maxrss=49152))
    monkeypatch.setattr(_worker.platform, "system", lambda: system)
    trial = _worker.measure("gzip:6", "memory", b"x" * 2**20)
    assert trial["compress_wall_s"] == 0.5
    assert trial["compress_cpu_s"] == 0.4
    assert trial["restore_wall_s"] == 0.25
    assert trial["restore_cpu_s"] == 0.1
    assert trial["peak_rss_bytes"] == 49152 * rss_multiplier
    summary = summarize([trial], 2**20)
    assert summary["compress_mib_s"]["median"] == 2
    assert summary["restore_mib_s"]["median"] == 4


def test_projection_rounds_up_at_integer_boundary():
    trial = {
        "archive_bytes": 3, "compress_wall_s": 1, "compress_cpu_s": 0.5,
        "restore_wall_s": 0.5, "restore_cpu_s": 0.25, "peak_rss_bytes": 1024,
    }
    sampled = 4
    report = {
        "schema_version": 1, "settings": {"mode": "memory"},
        "sample": {"input_bytes": sampled, "observed_bytes": MAX_BYTES},
        "results": [{"profile": "gzip:6", "status": "verified", "summary": summarize([trial], sampled)}],
    }
    result = recommend(report, DecisionOptions(max_rss_mib=1))
    row = result["candidates"][0]
    assert row["constraint_values"]["archive_bytes"] == (3 * MAX_BYTES + sampled - 1) // sampled
    assert row["constraint_values"]["peak_rss_bytes"] == 1024
