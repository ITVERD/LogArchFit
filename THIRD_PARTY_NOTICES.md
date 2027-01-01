# Third-party notices and provenance

The supplied ChatGPT prototype (0.0.1) is the local baseline. Project-specific
code, tests, scripts and documentation were developed with AI assistance.
[Provenance](docs/PROVENANCE.md) identifies which material is in each runtime
and which tools run separately. Owner clearance of the supplied material and
project attribution is pending.

The Python wheel and sdist carry the official Apache-2.0 LICENSE, NOTICE and
supplementary notices under `third_party_licenses/`. Optional codec wheels
are separately installed and retain their original dist-info notices.

| Component | Origin and license |
| --- | --- |
| Python standard library | [CPython licensing](https://docs.python.org/3/license.html), PSF-2.0 and historical/additional notices. The optional container retains CPython's full `LICENSE.txt`. |
| zlib used by gzip | [zlib license](https://zlib.net/zlib_license.html), Zlib. The benchmark reports the loaded runtime version. |
| `zstandard==0.26.0` | [Python distribution](https://pypi.org/project/zstandard/0.26.0/), BSD-3-Clause. The C backend bundles [Zstandard 1.6.0](https://github.com/facebook/zstd/tree/v1.6.0) under the BSD-3-Clause option. The upstream native notice accompanies this release. |
| `lz4==4.4.5` | [Python distribution](https://pypi.org/project/lz4/4.4.5/), BSD-3-Clause. Observed [liblz4 1.9.4](https://github.com/lz4/lz4/tree/v1.9.4/lib) is BSD-2-Clause. The upstream native notice accompanies this release. |
| Native supporting code | The LZ4 wheel's xxHash uses BSD-2-Clause. Zstandard's embedded xxHash uses the BSD option cited in its bundled header and Zstandard license. The [Python C API compatibility header](https://github.com/python/pythoncapi-compat) uses 0BSD. Source notices are included. |
| Container system libraries | [musl](https://musl.libc.org/) under MIT with its full COPYRIGHT and Alpine's [zlib](https://zlib.net/) under Zlib. The qualified image includes their APK package metadata and notices under `/usr/share/licenses/logarchfit-runtime`. [Inventory details](docs/PROVENANCE.md) |
| Policy verification tools | logrotate, GNU gzip and the Zstandard CLI are independently obtained and run in a disposable test container. [logrotate COPYING](https://github.com/logrotate/logrotate/blob/main/COPYING) · [GNU gzip](https://www.gnu.org/software/gzip/) · [Zstandard licensing](https://github.com/facebook/zstd#license) |

The earlier research repository was consulted as read-only background. Its
public root listing had no LICENSE or COPYING and the GitHub license API
returned HTTP 404. Its files, results and assets were excluded. Separate
local research benchmarks use explicitly attributed public external data.
The distributions contain the project's generator and synthetic test inputs.
