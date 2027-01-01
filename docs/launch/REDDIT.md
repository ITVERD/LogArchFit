# Comparing gzip, Zstandard and LZ4 against a log rotation budget

Draft for a community that permits project and benchmark discussions.

I’m reviewing LogArchFit by ITVERD, a local CLI for choosing compression
settings for rotated logs. It benchmarks the codecs, validates restoration
and gives a shortlist based on CPU time, wall time, restore time and peak
sample RSS. Reports contain metrics instead of sample content.

One example from the 0.1.0 synthetic run on an M1 Pro: on a 16 MiB JSONL sample,
gzip:6 produced 2,568,996 bytes, while zstd:9 produced 2,364,655 bytes.
Zstd:1 compressed at 883.8 MiB/s in memory, but zstd:9 took the lead on
archive size. The text sample chose a different profile for storage.
These are seven-run medians for the stated data and machine.

When deciding what to deploy, do you run a full rotation test on the target
filesystem, use a small representative sample, or start with a standard
level and revisit it only if retention becomes expensive? I’m interested
in what constraints are worth collecting in a local tool. Logs aren't
needed to share feedback.
