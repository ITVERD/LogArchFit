# Roadmap

The first candidate handles one stable regular file at a time, evaluates
one-shot codecs and projects their results to an archive and retention target.

1. Validate sampling quality across approved corpora and add dataset-aware
   uncertainty that distinguishes variation between files from repeat variation.
2. Compare streaming rotation binaries under release-specific filesystem and
   resource controls. Measure rotation and service reopen end to end using a
   disposable workload.
3. Consider multi-file budgets and concurrency, container platform variants
   and optional storage-cost parameters after gathering user feedback.
