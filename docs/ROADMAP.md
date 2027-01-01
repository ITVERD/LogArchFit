# Roadmap

LogArchFit 0.1.0 handles one stable regular file at a time, evaluates
one-shot codecs and projects their results to an archive and retention target.

1. Measure sampling bias with independently licensed data and report variation
   between files alongside repeat variation on one sample.
2. Compare streaming compressor invocations and service reopen behavior in
   disposable logrotate runs under disk and resource constraints.
3. Evaluate multi-file budgets and concurrency using reproducible workloads
   and maintainer feedback.

## Good first issues

| Task | Where to start | Acceptance |
| --- | --- | --- |
| Explain CSV units in a compact reference | `docs/METHODOLOGY.md`, `src/logarchfit/reports.py` | Cover wall and CPU seconds, byte ratios, p95 and RSS. Run the existing CLI tests. |
| Add one more synthetic log shape | `scripts/generate_data.py` | Use deterministic, fictitious events. Document the seed and expected input format. |
| Document how to compare two saved runs | `logarchfit report --format csv` | Show a comparison on two supplied synthetic runs and identify the metadata needed to interpret it. |
