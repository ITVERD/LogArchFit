# Competitive analysis

| Project | Source design and overlap | Upstream license and consequence |
| --- | --- | --- |
| [lzbench](https://github.com/inikep/lzbench) | Native throughput harness over many codecs. The [`bench/` driver](https://github.com/inikep/lzbench/tree/master/bench) loads input into memory and checks restored data. Useful for comparing codec implementations and establishing reference throughput. | [GPL v2 or v3 for bench/doc](https://github.com/inikep/lzbench/blob/master/LICENSE), with separate licenses for compressor and plugin code. Use results or an external executable independently if a future comparison needs it. |
| [logrotate](https://github.com/logrotate/logrotate) | System policy executor for retention, rotation and optional compression. `config.c` parses directives, and `logrotate.c` runs the rotation lifecycle. Its manual documents alternate compressor paths, options, extensions and delayed compression. | [GPL-2.0](https://github.com/logrotate/logrotate/blob/main/COPYING) as reported by GitHub. Policy interoperability is validated by invoking the OS tool in tests. |
| [CLP](https://github.com/y-scope/clp) | A log compression, search and analytics system. Its [core and compression/query coordinators](https://github.com/y-scope/clp/tree/main/components) expose a richer archive/search lifecycle for structured and unstructured logs. Requires adoption of a log-processing system to use those features. | [Apache-2.0](https://github.com/y-scope/clp/blob/main/LICENSE) for the repository root, with [NOTICE](https://github.com/y-scope/clp/blob/main/NOTICE) and component terms to review for any reuse. |
| [Logzip](https://github.com/logpai/logzip) | Research implementation using iterative clustering and log templates. Sources under [`logzip/`](https://github.com/logpai/logzip/tree/master/logzip) load, cluster and pack log structures. Adapting to another format can require templates and format information. | [MIT](https://github.com/logpai/logzip/blob/master/LICENSE). |
| [LogShrink](https://github.com/IntelligentDDS/LogShrink) | Research implementation with distinct [parsing, pattern extraction, compression and decompression modules](https://github.com/IntelligentDDS/LogShrink/tree/main/python_compression). The documented workflow uses a compiled parser and optional general-purpose codecs on extracted structures. | [MIT](https://github.com/IntelligentDDS/LogShrink/blob/main/LICENSE) for the repository, with further tool/data license checks needed where applicable. |
| [Prior JSONL experiment](https://github.com/metropolitStepan/devops-log-compression) | Compares gzip 1/6/9 over two trace-ID distributions, one repeated and one randomized. Public tree includes Python tooling, reports and a write-up. | GitHub reported no license, and the root contained no license file. Read-only research. |

**Product fit.** LogArchFit addresses the operator selecting archive settings
for existing flat files under explicit resource and retention constraints.
The practical value is one local workflow from bounded sampling, to compression
and verified restoration, to a Pareto frontier and a reviewable rotation
stanza. Its measured baseline is directly inspectable. Using gzip or zstd
preserves the operator's use of standard archive formats and logrotate.

The load test compares the eight included profiles on identical samples.
It excludes end-to-end search, storage ingestion and specialized template
compression. The project's competitive claim is the combination of empirical
constraints, portability of reports, retention projections and a review-only
policy workflow. The tested codec results apply to the stated workload and
platform. [Measurement results](BENCHMARK_RESULTS.md)
