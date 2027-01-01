# Show HN preparation notes

Internal outline for a maintainer who worked on the project to write the
submission personally after the repository is publicly runnable. HN forbids
generated or AI-edited submission text. [HN Guidelines](https://news.ycombinator.com/newsguidelines.html#generated) · [Show HN Guidelines](https://news.ycombinator.com/showhn.html)

- Topic for the title: a local CLI for measuring log archive trade-offs and
  choosing settings under explicit time, CPU and memory constraints.
- Concrete motivation: deciding how much restore time to trade for 8.0%
  smaller archives on the synthetic JSONL sample.
- Scope: same-byte restoration checks, JSON/CSV, offline operation, and
  review-only logrotate output. The code calls established libraries.
- Reproducible example: 16 MiB across seven windows, seven timed repeats,
  M1 Pro. Gzip:6 yielded 2,568,996 bytes vs zstd:9 at 2,364,655 bytes.
- Link destination once public: runnable repository with installation,
  synthetic workload generator and recorded results. Include a short
  question about selecting restore SLAs from sample runs.
