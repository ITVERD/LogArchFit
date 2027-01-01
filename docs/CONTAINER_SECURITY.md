# Container security assessment for 0.1.0

Rechecked 2027-01-01 UTC. The predecessor Alpine image matched five High
findings across two CVEs. The new image builds a separate application tree
and uses it as the sole content layer of a scratch runtime. It installs
musl and zlib into a new APK root with the actual package database and
copyright notices. The shipped CPython distribution uses its built-in
`_sha2` implementation for verification. The tree has no BusyBox executable,
OpenSSL libraries, Python TLS extension, package manager or compiler.

| Advisory | Upstream information and package decision |
| --- | --- |
| [CVE-2026-157324](https://nvd.nist.gov/vuln/detail/CVE-2026-157324) | NVD records a BusyBox `httpd` issue. The installed Alpine v3.25 security database did not identify a fixed revision for the CVE. Debian's [tracker](https://security-tracker.debian.org/tracker/CVE-2026-157324) still listed affected releases. The final image omits BusyBox itself. |
| [CVE-2026-120664](https://openssl-library.org/news/secadv/20261222.txt) | OpenSSL rates the certificate-validation issue Low, which differs from the predecessor's scanner severity. The advisory schedules the fixed OpenSSL 3.5.11 release for 2027-01-26. The Alpine v3.25 security database did not identify a fixed revision for the installed series. The final image omits the OpenSSL libraries. |

The full Alpine base, Debian bookworm and Debian 13 Distroless were
considered. The previous Debian and Alpine scans are preserved under the
0.1.0rc1 evidence. Debian 13 Distroless advertised the nonroot image at
`sha256:ea9e345788506e3b546f48ac256f461ab4c98bd08360878ae27fb1ec500304f0`.
It was considered at the manifest level. The public Chainguard Python
manifest request returned HTTP 403. The selected runtime provisions only
the application and the observed native dependencies, preserving package
metadata for scanning. [Alpine v3.25 security data](https://secdb.alpinelinux.org/v3.25/main.json)

Both final images were verified under an unprivileged user with a read-only
root and input mount and network disabled. Registry access was used during
the build. An x86-64 Docker image was tested under emulation on an arm64
host. Running Compose provides isolation defaults, while a direct Docker
invocation should use the options in
[`scripts/container-smoke.sh`](../scripts/container-smoke.sh).

The container scan uses Syft and Grype. The CycloneDX scan input includes the
actual bundled LZ4 and Zstandard versions recorded by the runtime. No VEX
or ignore file is applied in the scanner. The separate OpenVEX statement
documents absence of the affected components for the tested image IDs.
See the [release review](RELEASE_REVIEW.md) for per-platform results.

## Residual scanner results

The two final scans each contain 10 CPython 3.13.18 matches: seven Medium,
two Low and one Negligible. There are zero High and zero Critical matches,
including with the supplemental native-codec inventory. The complete results
are retained for [amd64](../dist/0.1.0/audit/linux-amd64/container-vulnerabilities.json)
and [arm64](../dist/0.1.0/audit/linux-arm64/container-vulnerabilities.json).

The Medium groups cover Windows archive path handling (CVE-2026-107784),
Python archive CLI extraction (CVE-2026-115791), HTTP response and cookie
handling (CVE-2026-147483 and CVE-2026-124249), POP and IMAP commands
(CVE-2025-15367 and CVE-2026-115559) and address resolution
(CVE-2026-116566). LogArchFit uses local regular files, never invokes the
Python archive extraction CLIs, and the tested container has no network
access. Those observations apply to the documented entrypoint and isolation
settings. Running the interpreter as a general-purpose application changes
the exposure. Track CPython security releases and repeat the scan on base
updates. [Python archive CLI advisory](https://nvd.nist.gov/vuln/detail/CVE-2026-115791) ·
[Python cookie handling advisory](https://nvd.nist.gov/vuln/detail/CVE-2026-124249)
