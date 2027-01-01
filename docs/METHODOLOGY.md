# Benchmark methodology

A file must be regular, readable by the invoking unprivileged user and stable
while sampled. LogArchFit opens every path component relative to an open
directory descriptor with `O_NOFOLLOW`. It checks inode, device, mode, size,
mtime and ctime before and after reading, and reopens the supplied path to
detect replacement. POSIX access control defines which data the process may
read. The checks are best effort on mutable filesystems. Use a rotated file or
snapshot on local storage. POSIX read access may update atime.

A file that fits the sample limit is read whole. Larger files use disjoint,
evenly spaced byte windows spanning the file, with first and last windows at
the ends when at least two are requested. Windows are concatenated verbatim,
including any partial lines at their boundaries. Maximum input is 16 MiB
across up to 16 windows. The default is 1 MiB across five.

Each profile and trial runs in a fresh, serial Python process. Warmups use
separate processes and can warm system caches. Seeded shuffling interleaves
profiles and the report records the executed order. Each trial restores its
own output and compares lengths and SHA-256 digests in the worker. Only
metrics and verification status leave the worker. Measurements exclude imports,
child startup, parent sampling, pipe transfer and checksum computation.

| Metric or mode | Measurement |
| --- | --- |
| Memory | Compress and restore an in-memory sample, timed separately. |
| File I/O | Read a staged temp file, compress, write, flush and fsync an anonymous archive. Restore from the temp archive, write, flush and fsync an anonymous restored file. Setup and post-write verification are excluded. This is warm-cache temporary-filesystem I/O. |
| Wall and CPU | Monotonic elapsed seconds and process user+system CPU seconds for each phase. CPU seconds are a quantity of work and cannot be read as host CPU utilization. |
| Memory | OS-reported worker peak RSS in bytes over the entire trial, including interpreter, imports, buffers and both phases. |
| Throughput | Uncompressed input bytes divided by elapsed time and by 2²⁰, in MiB/s for either phase. |
| Size | Archive bytes and archive fraction (archive bytes / input bytes). |
| Statistics | Raw numeric trials, minimum, median, nearest-rank p95 and maximum. At seven repeats p95 equals the maximum. |

Optional codecs use library-backed frame formats. The logrotate policy uses
installed CLI compressors, whose version, buffers and flags can affect field
performance. The worker process timeout
and aggregate worker wall-time budget stop timed-out work after the initial sampling stage. OS/filesystem stalls during the initial read can outlive that
budget. A failed trial disqualifies its profile. `--max-rss-mib` compares
observed sample RSS, while container memory and external OS limits can cap
resources. The file-I/O mode can write raw sampled bytes to anonymous
temporary files. With confidential logs, choose memory mode or a trusted
temporary filesystem, such as a private tmpfs. Anonymous files and memory
can still be paged to backing storage by the OS.

## Decision and uncertainty

CPU and wall limits use projected empirical p95. Archive size is ranked by
projected p95 bytes, rounding up. Sample RSS uses maximum observed bytes and
does not scale with target size. A profile must save storage. For feasible
profiles the Pareto frontier uses archive bytes, phase wall and CPU seconds,
and RSS. The selected goal minimizes archive bytes, compression wall time or
restoration wall time, with deterministic tie-breaks. Baseline deltas are
signed against measured gzip:6. No-fit returns all rejection reasons.

The target defaults to the full input file size. All byte and time projections
assume linear scaling from the sample. Repeat variation reflects the same
sample and machine, so it cannot quantify dataset representativeness.
Steady-state storage is daily input × retention days × archive fraction.
Multiply storage GiB by a price per GiB-month to estimate monthly cost.
Storage assumptions exclude active logs, delayed compression, transfers,
operations, price tiers and replica overhead.

## Reproduction

```sh
PYTHON_CMD=.venv/bin/python LOGARCHFIT_CMD=.venv/bin/logarchfit scripts/benchmark.sh
```

The script generates two deterministic 64 MiB-class synthetic files, samples
16 MiB each across seven windows and runs eight profiles in two modes, with
seven measurements and one warmup per cell. It saves JSON, aggregate and raw
CSV, and decision JSON. Use fresh workload directories for each regeneration.

For an independent research corpus, [Loghub's Zenodo record](https://zenodo.org/records/8196385)
lists Apache and HDFS datasets and checksums. Read the
[dataset terms](https://github.com/logpai/loghub/blob/master/LICENSE), including
research/academic scope and citation, and verify any particular dataset before
acquisition and use. Loghub describes some files as real system logs. Inspect
them privately for sensitive data, use a stable authorized sanitized copy with
the CLI, and keep source files outside the project. This candidate's published
measurement inputs would be synthetic only.
