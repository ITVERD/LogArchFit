# LogArchFit by ITVERD

LogArchFit measures how much disk space gzip, Zstandard and LZ4 save on your
logs and how much time, CPU and memory they use. It ranks the profiles that
meet your constraints, shows the trade-offs against gzip level 6 and can print
a draft logrotate stanza for a selected gzip or Zstandard profile.

[Русский README](README.ru.md) · [Methodology](docs/METHODOLOGY.md) ·
[Comparison](docs/COMPETITORS.md) · [Release review](docs/RELEASE_REVIEW.md)

## Install from PyPI

Once [0.1.0 is available on PyPI](https://pypi.org/project/logarchfit/0.1.0/),
install it in a Python 3.11–3.14 virtual environment on Linux or macOS.
The `codecs` extra adds Zstandard and LZ4.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'logarchfit[codecs]==0.1.0'
logarchfit --help
```

The [GitHub release](https://github.com/ITVERD/LogArchFit/releases/tag/v0.1.0)
also provides the wheel and its SHA-256 checksum.

## Run locally

Use Python 3.11–3.14 on Linux or macOS with an unprivileged account. From a
0.1.0 checkout, install the CLI with optional codecs in a virtual environment.
For a guided walkthrough, use the [synthetic demo](docs/DEMO.md).

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install '.[codecs]'
python scripts/generate_data.py workloads --mib 4
logarchfit benchmark workloads/synthetic.jsonl > benchmark.json
logarchfit recommend benchmark.json --max-wall-s 2 --max-restore-s 1 --max-rss-mib 96
logarchfit report benchmark.json --format csv > metrics.csv
logarchfit report benchmark.json --format csv --raw > trials.csv
```

The local wheel also installs with pip or pipx. With a base install, request gzip explicitly with `--profiles gzip:1 gzip:6 gzip:9`.
A report stores aggregate metrics and trials without the input path, log records
or sample hash. Use a rotated, stable file and an actual path with no symlink
components. Volume and timing can still disclose operational details.

To estimate a steady-state 30-day archive at 5 GiB/day and 0.02 currency
units per GiB-month, add these flags to `recommend`:

```sh
logarchfit recommend benchmark.json --daily-bytes 5368709120 --retention-days 30 \
  --price-per-gib-month 0.02 --format csv
```

## Review a rotation policy

Include the deployable profiles when producing the benchmark. The CLI writes
the draft to standard output. Review service log-reopen behavior, inherited
directives and binary paths using the target host before deploying it.

```sh
logarchfit benchmark workloads/synthetic.log --profiles gzip:6 zstd:3 > policy-benchmark.json
logarchfit policy policy-benchmark.json --log-path /var/log/example/app.log --rotate 14
```

Exit codes are `0` for success, `2` for invalid input or unsupported policy,
`3` for a benchmark with unavailable or failed profiles (the report is
retained), and `4` for no verified profile meeting the constraints.

## Container

The versioned [GHCR image](https://github.com/orgs/ITVERD/packages/container/package/logarchfit)
contains Linux amd64 and arm64 variants. Once the package is public, Docker
selects the host architecture automatically.

```sh
docker pull ghcr.io/itverd/logarchfit:0.1.0
docker run --rm --network none --read-only ghcr.io/itverd/logarchfit:0.1.0 --help
```

Build from a checkout with Compose. The Linux amd64 and arm64 image uses a minimal Python runtime. Compose selects
an unprivileged user, read-only mounts
and root filesystem, a bounded temporary filesystem, and a disabled network.

```sh
docker compose build
docker compose run --rm logarchfit benchmark /data/synthetic.jsonl --mode file-io
```

`LOGARCHFIT_INPUT` may point to a readable local directory. Image installation
and builds can fetch dependencies. Analysis runs locally. For `docker run`
use the isolation flags in [the container smoke script](scripts/container-smoke.sh).

Apache License 2.0. [LICENSE](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
