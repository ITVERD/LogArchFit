# Try LogArchFit on synthetic logs

This demo needs a local 0.1.0 checkout and Python 3.11–3.14 on Linux or macOS.
Install the optional codecs, then run the demo against a new output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install '.[codecs]'
scripts/demo.sh workloads/demo
```

The script generates text and JSONL logs, compares three profiles on a
1 MiB sample, and prints archive sizes and the storage recommendation.
Open `metrics.csv` in the output directory to compare observed wall time,
compression CPU time and RSS. `decision.json` contains the projected budget
and the candidate ranking. `logrotate.conf` is a review-only example
generated from a separate run with gzip and Zstandard profiles.

For a separate decision prioritizing recovery speed:

```sh
logarchfit recommend workloads/demo/benchmark.json --goal restore --max-rss-mib 96
```

Synthetic results are sensitive to sample and platform. The command uses
observed samples and linear estimates for a target log file. It is normal
for the winning profile to change if the workload or goal changes.
[Full benchmark methodology](METHODOLOGY.md)
