# Benchmark results

## 0.1.0 release verification

Run on 2027-01-01 UTC on Apple M1 Pro (10 logical CPUs, 16 GiB RAM),
macOS arm64 (Darwin 25.6.0), CPython 3.13.15. Gzip used zlib 1.2.12.
The Zstandard C backend used python-zstandard 0.26.0 / Zstandard 1.6.0,
and LZ4 used python-lz4 4.4.5 / liblz4 1.9.4. Seven measured trials and
one warmup per profile used seed 2027 in all workload cells.

On the two project-generated 64 MiB-class logs, four cells of 16 MiB per
sample (each input in memory and file-I/O modes) completed **224 timed
trials and 32 warmups**. Archive sizes for all eight profiles matched the
candidate measurements below. Speeds are fresh medians for this release.

| Synthetic input and mode | gzip:6 archive bytes | Smallest tested archive | Its compress MiB/s | gzip:6 compress MiB/s |
| --- | ---: | --- | ---: | ---: |
| jsonl, memory | 2,568,996 | zstd:9, 2,364,655 bytes | 97.8 | 108.3 |
| jsonl, file-io | 2,568,996 | zstd:9, 2,364,655 bytes | 96.8 | 103.8 |
| log, memory | 4,588,599 | zstd:1, 4,183,446 bytes | 596.5 | 58.6 |
| log, file-io | 4,588,599 | zstd:1, 4,183,446 bytes | 514.9 | 57.6 |

### Independent public inputs

The full small files were used in memory mode. All 168 timed trials and
24 warmups passed restoration. These cases are separate from synthetic
comparisons and cover small real log excerpts and a public software fixture.

| Input | Bytes | gzip:6 | zstd:1 | zstd:3 | zstd:9 | lz4:0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Loghub Apache, server error-log excerpt | 171,239 | 9,989 | 10,304 | 10,806 | 8,678 | 18,963 |
| Loghub HDFS, system-log excerpt | 287,848 | 55,103 | 50,752 | 54,074 | 48,792 | 92,573 |
| OpenTelemetry filelog test fixture | 108 | 98 | 93 | 93 | 93 | 106 |
All numbers in the codec columns are median archive bytes. Source snapshots
and SHA-256 values:

- [Loghub Apache/Apache_2k.log](https://github.com/logpai/loghub/blob/374038faa4ca122dd7ca0730372c0b78f76f8597/Apache/Apache_2k.log) –
  `c7efa3eb686e3a96bd2f8f4457b2a7887e9cf2f3649327f1b4e87af841363ce8`.
- [Loghub HDFS/HDFS_2k.log](https://github.com/logpai/loghub/blob/374038faa4ca122dd7ca0730372c0b78f76f8597/HDFS/HDFS_2k.log) –
  `7c967000980c086ed55fa6544ba4f05fe66d44622795e890c68caf8bbb635035`.
- [OpenTelemetry simple.log](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/339dd56bf8b9d07cfbaa7b203f403350f22bf823/receiver/filelogreceiver/testdata/simple.log) –
  `1a9aed5d85568de91206077cca17973d613aaca50997a2fcafde78fd8977f985`.

Loghub makes datasets available subject to its research/academic scope and
attribution terms. Cite Jieming Zhu, Shilin He, Pinjia He, Jinyang Liu and
Michael R. Lyu, *Loghub: A Large Collection of System Log Datasets for
AI-driven Log Analytics*, ISSRE 2023. The 108-byte OpenTelemetry input is an
Apache-2.0 test fixture rather than a live service trace. The raw external
inputs and their source notices are kept in the ignored local dataset
directory. [Loghub](https://github.com/logpai/loghub) ·
[Loghub terms](https://github.com/logpai/loghub/blob/master/LICENSE) ·
[Paper](https://arxiv.org/abs/2008.06448) ·
[OpenTelemetry license](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/339dd56bf8b9d07cfbaa7b203f403350f22bf823/LICENSE)

### Why the Zstandard sizes are nonmonotone

On the exact same synthetic JSONL sample, zstd:1 produced **2,392,922**
bytes, zstd:3 **2,693,106**, and zstd:9 **2,364,655**. Zstandard levels map
to different search and parsing strategies, match tables and window
parameters, and defaults can depend on the input size. A higher level
changes the shape of the sequences fed to the entropy encoder, so it
optimizes for a general speed/ratio preference with no per-input monotonic
size promise. The same byte-for-byte size pattern was reproduced in both
modes. LogArchFit ranks the observed outcomes and makes no assumption that
a higher level is smaller. [Zstandard manual](https://github.com/meta/zstd/blob/dev/programs/zstd.1.md) ·
[Compression parameters](https://github.com/meta/zstd/blob/dev/doc/zstd_manual.html)

Raw JSON/CSV are in the local `dist/0.1.0/benchmarks/` release evidence.
Use `scripts/benchmark.sh` to reproduce the synthetic runs. For each
attributed public sample, run
`logarchfit benchmark SAMPLE --repeats 7 --warmups 1 --seed 2027`.
The actual small excerpts support cross-checking archive sizes and
restoration. They provide no server-scale throughput or retention evidence.

## Historical 0.1.0rc1 measurements

Run on 2027-01-01 UTC on Apple M1 Pro (10 logical CPUs, 16 GiB RAM),
macOS arm64 (Darwin 25.6.0), CPython 3.13.15. Gzip used zlib 1.2.12,
the Zstandard C backend used python-zstandard 0.26.0 / Zstandard 1.6.0,
and LZ4 used python-lz4 4.4.5 / liblz4 1.9.4. Both files were synthetic.
The JSONL file was 67,109,038 bytes and the text file was 67,108,961 bytes.
Each run used a 16 MiB sample selected across seven windows, shuffled seed
2027, seven measured attempts and one warmup per profile. All 224 measured
attempts and 32 warmups completed and passed SHA-256 round-trip checks.

Archive size and speed are medians, CPU is median compression CPU time,
and RSS is maximum worker RSS. File-I/O paths were on the local macOS
temporary filesystem. See [methodology](METHODOLOGY.md) for timer boundaries.

| Sample | Mode | Profile | Archive bytes | Compress MiB/s | Restore MiB/s | CPU ms | Peak RSS MiB |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| jsonl | memory | gzip:1 | 3,054,457 | 250.4 | 1,078.6 | 63.8 | 78.0 |
| jsonl | memory | gzip:6 | 2,568,996 | 108.9 | 1,149.1 | 146.4 | 77.4 |
| jsonl | memory | gzip:9 | 2,401,784 | 35.1 | 1,081.1 | 454.2 | 76.4 |
| jsonl | memory | zstd:1 | 2,392,922 | 912.4 | 1,917.3 | 17.4 | 57.9 |
| jsonl | memory | zstd:3 | 2,693,106 | 592.0 | 1,718.7 | 26.9 | 59.0 |
| jsonl | memory | zstd:9 | 2,364,655 | 102.2 | 1,789.4 | 156.0 | 68.0 |
| jsonl | memory | lz4:0 | 4,391,705 | 840.7 | 2,756.8 | 19.0 | 77.3 |
| jsonl | memory | lz4:9 | 3,566,295 | 71.6 | 2,534.3 | 222.9 | 76.8 |
| jsonl | file-io | gzip:1 | 3,054,457 | 238.8 | 787.6 | 66.2 | 88.7 |
| jsonl | file-io | gzip:6 | 2,568,996 | 104.0 | 817.2 | 152.3 | 87.9 |
| jsonl | file-io | gzip:9 | 2,401,784 | 35.1 | 792.5 | 454.2 | 87.5 |
| jsonl | file-io | zstd:1 | 2,392,922 | 800.1 | 1,408.3 | 19.6 | 76.2 |
| jsonl | file-io | zstd:3 | 2,693,106 | 530.5 | 1,350.1 | 29.6 | 77.5 |
| jsonl | file-io | zstd:9 | 2,364,655 | 102.9 | 1,267.0 | 154.5 | 86.3 |
| jsonl | file-io | lz4:0 | 4,391,705 | 711.4 | 1,718.4 | 21.6 | 81.7 |
| jsonl | file-io | lz4:9 | 3,566,295 | 69.7 | 1,244.8 | 227.3 | 80.0 |
| log | memory | gzip:1 | 5,214,361 | 160.8 | 783.6 | 99.1 | 87.5 |
| log | memory | gzip:6 | 4,588,599 | 57.5 | 665.2 | 274.0 | 85.7 |
| log | memory | gzip:9 | 4,460,482 | 23.3 | 677.0 | 684.5 | 84.9 |
| log | memory | zstd:1 | 4,183,446 | 606.8 | 1,325.0 | 26.3 | 59.7 |
| log | memory | zstd:3 | 4,513,463 | 352.4 | 1,262.6 | 45.1 | 60.8 |
| log | memory | zstd:9 | 4,366,414 | 63.4 | 1,065.9 | 248.8 | 69.9 |
| log | memory | lz4:0 | 7,618,352 | 532.6 | 2,478.9 | 29.8 | 80.4 |
| log | memory | lz4:9 | 6,085,897 | 53.2 | 1,847.3 | 299.7 | 79.3 |
| log | file-io | gzip:1 | 5,214,361 | 158.8 | 635.8 | 99.8 | 95.5 |
| log | file-io | gzip:6 | 4,588,599 | 58.2 | 586.5 | 272.4 | 93.5 |
| log | file-io | gzip:9 | 4,460,482 | 22.9 | 575.5 | 694.2 | 93.0 |
| log | file-io | zstd:1 | 4,183,446 | 521.1 | 938.3 | 29.8 | 79.7 |
| log | file-io | zstd:3 | 4,513,463 | 327.6 | 1,020.4 | 47.9 | 81.1 |
| log | file-io | zstd:9 | 4,366,414 | 61.3 | 824.1 | 258.1 | 90.2 |
| log | file-io | lz4:0 | 7,618,352 | 470.8 | 1,431.1 | 32.8 | 87.8 |
| log | file-io | lz4:9 | 6,085,897 | 51.2 | 1,306.3 | 308.3 | 84.9 |

In memory mode, zstd:9 gave the smallest JSONL archive (2,364,655 bytes,
8.0% smaller than gzip:6) and compressed at 102.2 MiB/s. Zstd:1 gave the
smallest text archive (4,183,446 bytes, 8.8% smaller than gzip:6) and
compressed at 606.8 MiB/s. LZ4:0 had the highest median restore throughput
on both file types and in both modes. JSONL zstd:1 also had the highest
compression throughput in memory mode and produced a smaller archive than
zstd:3 in this run.

See `dist/benchmarks/` for the four JSON reports, matching aggregate and
raw CSVs, and four constraint decisions. The default storage selection was
zstd:9 for JSONL and zstd:1 for text in both modes. At 5 GiB/day and 30 days,
the JSONL run projects about 21.1 GiB compressed for zstd:9 vs 23.0 GiB for
gzip:6 with a constant archive fraction. These projections use the same
synthetic sample and repeat variability.

Synthetic file SHA-256 values for independent regeneration:

- JSONL: `8407e5914a82548e2930403f2c5983a88aebf739d82f3e982fae92224905cac5`
- Text: `53ec4c4126a316024004df718238c8a522424dbb540a467042d7c032c51a4ee0`
