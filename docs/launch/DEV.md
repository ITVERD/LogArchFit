# Benchmark log compression for the restore window you actually have

Draft for maintainer review. AI-generated draft based on local measurement outputs.

A smaller archive helps retention. During an incident, restore time matters,
too. LogArchFit by ITVERD turns those requirements into a local benchmark and
then checks which measured profiles fit them.

On an Apple M1 Pro with CPython 3.13.15 we compared eight gzip, Zstandard
and LZ4 settings in the 0.1.0 verification. Each profile was measured seven times on 16 MiB samples
taken from synthetic JSONL and text inputs. We tested in memory and with
timed temp-file reads, writes and fsync. Every measured trial passed a
SHA-256 round trip.

On JSONL in memory, zstd:9 produced 2,364,655 bytes versus 2,568,996 for
gzip:6. Zstd:1 produced a slightly larger archive but compressed at 883.8
MiB/s versus 97.8 MiB/s for zstd:9. On the text sample, zstd:1 produced
the smallest archive of the eight profiles. LZ4:0 led the median restore
throughput on both samples. [Full local measurements](../BENCHMARK_RESULTS.md)

```sh
logarchfit benchmark workloads/synthetic.jsonl > benchmark.json
logarchfit recommend benchmark.json --goal restore --max-wall-s 1 --max-rss-mib 96
logarchfit report benchmark.json --format csv --raw > trials.csv
```

The timing limits apply to linear projections of observed p95, and RSS is
the observed sample peak. At seven repeats the nearest-rank p95 is the
maximum. Keep those assumptions visible when comparing decisions across
hosts. For a logrotate draft, benchmark deployable gzip or Zstandard
profiles and verify the application's behavior when the log is renamed.

A useful follow-up would be comparing the same codec settings on a target
filesystem and checking whether the profile changes once restore time
becomes the primary goal.
