# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
from unittest.mock import patch

import pytest

from logarchfit import core
from logarchfit._worker import measure
from logarchfit.codecs import PROFILES, load_codec
from logarchfit.core import BenchmarkOptions, benchmark
from logarchfit.sampling import Sample, sample_file


@pytest.fixture
def snapshot() -> Sample:
    payload = b'{"service":"app","status":200}\n' * 1000
    return Sample(payload, len(payload), ((0, len(payload)),), 0.01)


@pytest.mark.parametrize("profile", PROFILES)
def test_all_profiles(profile, snapshot):
    result = measure(profile, "memory", snapshot.data)
    assert 0 < result["archive_bytes"] < len(snapshot.data)
    assert result["compress_wall_s"] > 0
    assert result["restore_wall_s"] > 0
    assert result["peak_rss_bytes"] > 0


def test_file_io(snapshot):
    assert measure("zstd:3", "file-io", snapshot.data)["restore_cpu_s"] > 0


def test_round_trip_error(snapshot):
    from logarchfit import _worker
    from logarchfit.codecs import Codec

    with patch.object(_worker, "load_codec", return_value=Codec(bytes, lambda _: b"bad", "stub")):
        with pytest.raises(ValueError, match="round-trip"):
            measure("gzip:6", "file-io", snapshot.data)


def test_versions_and_profiles():
    assert "zlib" in load_codec("gzip:1").implementation
    assert "Zstandard" in load_codec("zstd:3").implementation
    assert "liblz4" in load_codec("lz4:0").implementation
    with pytest.raises(ValueError, match="unknown"):
        load_codec("zstd:-1")


def test_isolated_benchmark(snapshot):
    options = BenchmarkOptions(("gzip:1", "zstd:3", "lz4:0"), repeats=2, seed=2)
    result = benchmark(snapshot, options)
    assert len(result["trial_order"]) == 3
    assert result["trial_order"][0] == ["zstd:3", "lz4:0", "gzip:1"]
    for row in result["results"]:
        assert row["status"] == "verified"
        assert len(row["trials"]) == 2
        assert 0 < row["summary"]["archive_fraction"]["median"] < 1
        assert row["summary"]["compress_mib_s"]["median"] > 0


@pytest.mark.parametrize("overrides", [
    {"profiles": ()}, {"profiles": ("gzip:6", "gzip:6")}, {"profiles": ("gzip:2",)},
    {"mode": "bad"}, {"warmups": 4}, {"repeats": 0}, {"seed": -1},
    {"timeout_s": float("inf")}, {"budget_s": float("nan")},
])
def test_bad_options(snapshot, overrides):
    with pytest.raises(ValueError):
        benchmark(snapshot, BenchmarkOptions(**overrides))


def test_invalid_sample():
    with pytest.raises(ValueError):
        benchmark(Sample(b"", 0, (), 0))


def test_worker_failures_and_budget(snapshot, monkeypatch):
    from subprocess import TimeoutExpired
    from types import SimpleNamespace

    monkeypatch.setattr(core.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=3))
    options = BenchmarkOptions(("zstd:3",), warmups=0, repeats=2)
    assert benchmark(snapshot, options)["results"][0]["status"] == "unavailable"
    monkeypatch.setattr(core.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=-9))
    assert benchmark(snapshot, options)["results"][0]["status"] == "worker-error"
    with patch.object(core.subprocess, "run", side_effect=TimeoutExpired(["worker"], 1)):
        assert benchmark(snapshot, options)["results"][0]["status"] == "trial-timeout"
    times = iter((0, 1000))
    monkeypatch.setattr(core, "monotonic", lambda: next(times))
    options = BenchmarkOptions(("gzip:6",), warmups=0, repeats=1, budget_s=2)
    assert benchmark(snapshot, options)["results"][0]["status"] == "budget-exhausted"


def test_worker_gets_minimal_environment(snapshot, monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setenv("SYNTHETIC_TEST_SECRET", "test-marker")
    def run(command, **kwargs):
        assert "test-marker" not in repr(command)
        assert kwargs["env"] == {"LC_ALL": "C"}
        assert kwargs["input"] == snapshot.data
        return SimpleNamespace(returncode=3)

    monkeypatch.setattr(core.subprocess, "run", run)
    assert core._trial(snapshot.data, "lz4:9", "memory", 10)[0] == "unavailable"


def test_worker_main(monkeypatch, capsys):
    import io
    from types import SimpleNamespace

    from logarchfit import _worker

    monkeypatch.setattr(_worker.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"abc" * 100)))
    monkeypatch.setattr(_worker.sys, "argv", ["worker", "gzip:1", "memory"])
    assert _worker.main() == 0
    assert "archive_bytes" in capsys.readouterr().out
    assert _worker.main() == 2
    for error, code in ((ImportError(), 3), (RuntimeError(), 2)):
        monkeypatch.setattr(_worker.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"abc")))
        with patch.object(_worker, "measure", side_effect=error):
            assert _worker.main() == code


def test_windows_cover_the_file(tmp_path):
    p = tmp_path.resolve() / "data.log"
    source = bytes(range(100))
    p.write_bytes(source)
    sample = sample_file(p, 14, 3)
    assert sample.windows == ((0, 5), (48, 5), (96, 4))
    assert sample.data == source[:5] + source[48:53] + source[-4:]
    assert sample_file(p, 100).data == source
    assert sample_file(p, 6, 1).data == source[:6]
    assert sample_file(p, 2, 7).data == source[:1] + source[-1:]
    assert p.read_bytes() == source


def test_file_types_and_links(tmp_path):
    import os

    parent = tmp_path.resolve()
    data = parent / "data.log"
    data.write_bytes(b"fixture")
    link = parent / "link"
    link.symlink_to(data)
    dir_link = parent / "dir-link"
    dir_link.symlink_to(parent, target_is_directory=True)
    fifo = parent / "fifo"
    os.mkfifo(fifo)
    for path in (parent, link, dir_link / data.name, fifo, Path("/"), parent / ".." / data.name):
        with pytest.raises((OSError, ValueError)):
            sample_file(path)
    with pytest.raises(ValueError):
        sample_file(data, 0)
    data.write_bytes(b"")
    with pytest.raises(ValueError, match="empty"):
        sample_file(data)


@pytest.mark.parametrize("replace", (False, True))
def test_sampling_detects_changes(tmp_path, monkeypatch, replace):
    import os

    path = tmp_path.resolve() / "rotating.log"
    path.write_bytes(b"before" * 100)
    pread = os.pread

    def change(file, length, offset):
        data = pread(file, length, offset)
        if replace:
            path.unlink()
        path.write_bytes(b"changed")
        return data

    monkeypatch.setattr(os, "pread", change)
    with pytest.raises(ValueError, match="changed"):
        sample_file(path, 8, 1)
