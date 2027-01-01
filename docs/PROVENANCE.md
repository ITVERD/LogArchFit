# Provenance and license review

## Project and research inputs

| Component | Origin and reuse |
| --- | --- |
| Source baseline | Supplied local ChatGPT-generated starter 0.0.1. The owner identified it as the source for this standalone project. The CLI moved to `logarchfit`, the supplied prototypes were revised, and the original archive was preserved adjacent to the repository. |
| Core and CLI | Project-specific Python code produced during this engineering cycle, drawing on the supplied prototype's approach and Python APIs. Codecs link through installed bindings. |
| Tests, benchmark data, automation and docs | Authored in this project. The deterministic generator contributes synthetic data only. Sources for factual research are named in the analysis and notices. No upstream source, artwork, datasets or previous benchmark results are vendored. |
| Earlier research repository | The public API supplied a readable root and returned 404 for the license endpoint on 2027-01-01. The README described memory-only gzip-level experiments over synthetic JSONL. It is a read-only reference. [Public source](https://github.com/metropolitStepan/devops-log-compression) |
| Project license | The supplied LICENSE matched the official 11,358-byte Apache License 2.0 byte for byte, SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`. Core sources and metadata declare Apache-2.0. [Official license](https://www.apache.org/licenses/LICENSE-2.0.txt) |

The preserved starter archive has SHA-256 `acf82c94b63c84b4b4493bf99fb1f3f47bb06a47f6b5c5139e1f6fe0926e4eb2`.

The owner needs to confirm authority over the supplied prototype and the
ITVERD attribution prior to redistribution. The NOTICE records attribution
without assigning a legal copyright holder.

## Dependencies and redistribution

The bare Python project has no third-party PyPI requirements. The optional
`codecs` extra has two pinned distributions. Their metadata declared no
mandatory third-party Python dependencies for the installed configuration.
Their BSD bindings and upstream native notices permit redistribution with
attribution and license conditions. See [Third-party notices](../THIRD_PARTY_NOTICES.md).

The downloaded source distributions were inspected for embedded notices.
For lz4 4.4.5, SHA-256
`5f0b9e53c1e82e88c10d7c180069363980136b9d7a8306c4dca4f760d60c39f0`.
For zstandard 0.26.0, SHA-256
`f8512a3ab00919f3a0352a02478b342bf33f6e71909a07e68a30a87b16c96471`.
In addition to the binding licenses, the runtime libraries retain BSD
notices for native LZ4, native Zstandard and xxHash. The Python C API
compatibility header carries 0BSD. The Linux and macOS distributions can
link native libraries differently. Reports identify the loaded implementations.

Setuptools is a separately invoked MIT-licensed build backend.
Testing, linting, auditing, rendering and CI dependencies are tooling.
The inventory `dist/audit/local-python-licenses.tsv` lists the resolved
local development graph and available metadata for license review. MIT,
BSD, Apache, PSF and MPL appear in the graph, and docutils includes files
with separate GPL terms. These development tools are absent from the
LogArchFit wheel and runtime dependencies. The release scanner images and
GitHub Actions also run separately. The logrotate integration invokes GPL
binaries only in a local test container and emits a configuration authored
for the project.

The Docker runtime uses a pinned Python Alpine base and applies available
Alpine package updates during the build. To
redistribute the image, retain package notices and review any corresponding
source obligations for the exact Alpine/CPython packages and platform distributed. Local SBOMs capture the built platform's detected packages. They
are evidence for review and may omit statically bundled native components.
The project provides supplementary upstream notices and the identified native
versions in this document and in benchmark results. A multi-architecture
image requires a platform-specific scan and notice review for each manifest.
