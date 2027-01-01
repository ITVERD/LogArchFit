# Third-party notices and provenance

The supplied ChatGPT prototype (0.0.1) is the local source baseline. The
release candidate retains the core approach of bounded sampling, gzip/zstd/LZ4
library adapters, round-trip verification, and comparison against constraints.
The revised sampling, subprocess benchmark, decision, report and policy
implementations, fixtures, CI and documentation were authored for this project.
The owner must confirm the right to release the supplied material and approve
the project attribution before public distribution. See [provenance](docs/PROVENANCE.md).

The wheel and sdist contain project code, the official Apache-2.0 LICENSE,
NOTICE, this notice and the supplementary native license texts under
`third_party_licenses/`. Optional codec wheels are separately installed.
Preserve their own dist-info license files. The container brings those wheels
together with the upstream CPython/Debian runtime and carries their notices.

| Component | Origin and license |
| --- | --- |
| Python standard library (including gzip, zlib bindings and hashlib) | [CPython licensing](https://docs.python.org/3/license.html), PSF-2.0 and historical/additional notices; host runtime provided independently in a Python install. |
| zlib used by gzip | [zlib license](https://zlib.net/zlib_license.html), Zlib. Exact runtime version is reported. |
| `zstandard==0.26.0` | [Python distribution](https://pypi.org/project/zstandard/0.26.0/), BSD-3-Clause. Observed C backend bundles [Zstandard 1.6.0](https://github.com/facebook/zstd/tree/v1.6.0) under the BSD-3-Clause option. The upstream native notice accompanies this release. |
| `lz4==4.4.5` | [Python distribution](https://pypi.org/project/lz4/4.4.5/), BSD-3-Clause for bindings. Observed [liblz4 1.9.4](https://github.com/lz4/lz4/tree/v1.9.4/lib) is BSD-2-Clause. The upstream native notice accompanies this release. |
| Native supporting code | The LZ4 wheel's xxHash uses BSD-2-Clause. Zstandard's embedded xxHash uses the BSD option cited in its bundled header and Zstandard license. Both source notices accompany this release. The [Python C API compatibility header](https://github.com/python/pythoncapi-compat) uses 0BSD. |
| logrotate, gzip CLI, zstd CLI | Separate operating-system executables used to check policy stanzas in a disposable test image. [logrotate COPYING](https://github.com/logrotate/logrotate/blob/main/COPYING) · [GNU gzip](https://www.gnu.org/software/gzip/) · [Zstandard licensing](https://github.com/facebook/zstd#license) |
| Container base | [Docker Official Image for Python](https://hub.docker.com/_/python) over Debian bookworm-slim includes independent system packages under their own licenses. Inventory and source obligations are recorded in the release evidence. |

The initial research repository was consulted as read-only background. Its
public root listing had no LICENSE or COPYING and the GitHub license API
returned HTTP 404. Its files, benchmark outputs and assets were excluded.
The benchmark distributions use the project's synthetic generator.
