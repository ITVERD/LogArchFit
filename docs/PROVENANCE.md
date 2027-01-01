# Provenance and license review

Reviewed for LogArchFit 0.1.0 on 2027-01-01 UTC.

## Source and research inputs

| Class | Material and origin |
| --- | --- |
| Owner-provided baseline | Local ChatGPT-generated starter 0.0.1, supplied as the basis for this project. The preserved starter archive has SHA-256 `acf82c94b63c84b4b4493bf99fb1f3f47bb06a47f6b5c5139e1f6fe0926e4eb2`. |
| Project-specific code and text | The Python CLI, sampling, workers, recommendation and policy code, tests, build scripts, GitHub workflows and documentation derive from that starter or were authored with Codex in this workspace. The owner supplied goals, constraints and review direction. The reviewed implementation history provides no basis for labeling particular source files as solely human-authored. |
| Third-party implementations | The Python application calls gzip, Zstandard and LZ4 through published libraries. Docker copies a subset of CPython from the pinned official Python build and installs signed Alpine runtime packages into a separate root. The optional Python wheels contain their own vendored compression code. These binaries and Python standard-library files are third-party material with the terms below. |
| External research and fixtures | Earlier devops-log-compression repository used for research only. On 2027-01-01 its license API returned HTTP 404 and the public root presented no license. Source files, figures and benchmark results were excluded. Local downloaded data from Loghub and OpenTelemetry remains outside the shipped project. [Public research repository](https://github.com/metropolitStepan/devops-log-compression) · [Benchmark sources](BENCHMARK_RESULTS.md) |
| Project license | The supplied 11,358-byte file matched the official Apache License 2.0 byte for byte with SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`. Core sources and metadata declare Apache-2.0. [Official license](https://www.apache.org/licenses/LICENSE-2.0.txt) |

The Git author identity `LogArchFit workspace <logarchfit@users.noreply.invalid>`
identifies local agent commits. It is not a copyright assertion. The NOTICE
uses ITVERD as a brand attribution. There is no identified corporate
rights holder in the distribution metadata. Owner decisions about rights
and release are listed in [OWNER_APPROVAL.md](OWNER_APPROVAL.md).

## Python dependencies

The base wheel has zero PyPI runtime dependencies. The optional `codecs` extra
pins python-zstandard 0.26.0 and python-lz4 4.4.5. Their installed configuration
has zero further mandatory Python requirements. The table in
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) records the binding and bundled
native licenses. The distributions include the additional BSD and 0BSD
notices and preserve the original notices in separately installed wheels.

The source distributions inspected in the candidate review had SHA-256
`f8512a3ab00919f3a0352a02478b342bf33f6e71909a07e68a30a87b16c96471`
for zstandard 0.26.0 and
`5f0b9e53c1e82e88c10d7c180069363980136b9d7a8306c4dca4f760d60c39f0`
for lz4 4.4.5. The same pinned releases are used in 0.1.0.
Native Zstandard, LZ4, xxHash and pythoncapi-compat notices were checked
individually. Codec version strings come from the libraries actually loaded.

Setuptools is a separately invoked MIT-licensed build backend.
Testing, linting, pipx installation checks and auditing take place in
development environments. The resolved local direct and transitive graph
is recorded in [the license inventory](../dist/0.1.0/audit/python-licenses.tsv).
It includes MIT, BSD, Apache, PSF and MPL, plus component-specific terms
where applicable (for example docutils files). Those development tools are
not packaged as runtime requirements. GPL-bearing logrotate and GNU gzip are
only run as separate commands in a disposable policy verification image.

## Container redistribution

The final image has its own files copied into a single runtime tree.
The CPython executable and selected standard-library files originate from
Docker's official Python 3.13 Alpine image pinned in the Dockerfile. CPython's
distributed license file is retained. The final image uses an independent
APK root with musl and zlib, and keeps the package database, base release
metadata and exact upstream copyright texts under
`/usr/share/licenses/logarchfit-runtime`. The construction excludes the
builder's shell, compiler, package manager, network clients and OpenSSL
libraries from the distributed image.

| Package | Runtime source | Terms |
| --- | --- | --- |
| musl 1.2.6-r9 | [Alpine APKBUILD at installed revision](https://github.com/alpinelinux/aports/blob/f38c79623bcab99467ca6e99bc76a85f6bdd0ba7/main/musl/APKBUILD), [musl 1.2.6 source](https://musl.libc.org/releases/musl-1.2.6.tar.gz) | MIT and upstream subset notices in [COPYRIGHT](../runtime_licenses/musl-1.2.6.txt). The archive was checked against the APKBUILD SHA-512. |
| zlib 1.4-r0 | [Alpine APKBUILD at installed revision](https://github.com/alpinelinux/aports/blob/b2950bb0ed4be3c96c018350a4d1848316bf211c/main/zlib/APKBUILD), [zlib 1.4 source](https://zlib.net/fossils/zlib-1.4.tar.gz) | [Zlib license](../runtime_licenses/zlib-1.4.txt). |
| CPython 3.13 | [Docker Official Image](https://hub.docker.com/_/python) and [CPython source](https://github.com/python/cpython/tree/v3.13.18) | PSF-2.0 and all historical and component terms in the supplied `LICENSE.txt`. |
| Python codec bindings and native code | Pinned PyPI artifacts selected by `requirements-container.txt`. LZ4 is built from the checksum-verified source distribution for musl. | BSD-3-Clause, BSD-2-Clause and 0BSD as described in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). |

Preserve these notices and the per-platform source and package identity when
distributing the container. Recheck the APK distribution obligations if a
new image adds packages or updates their versions. Compare build-stage package
lists separately from the runtime SBOM. The build toolchain and the GPL
policy test image are outside this distribution.
