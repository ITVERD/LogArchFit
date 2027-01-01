# LogArchFit by ITVERD

Site copy for owner review after a release decision.

## Choose a log archive profile from measurements

LogArchFit is a local command-line tool for Linux and macOS. It compares gzip,
Zstandard and LZ4 on samples of a stable log file. It measures archive size,
compression and restore time, CPU time and peak worker memory, and checks
that each archive restores the original sampled bytes.

Feed the benchmark into the recommendation command to compare profiles under
your constraints. JSON and CSV keep the results available for review. The
logrotate command prints a draft policy for a selected gzip or Zstandard
profile so an operator can review paths and the service's reopen procedure.

The project includes a deterministic synthetic demo, a reproducible benchmark
and English and Russian usage instructions. The benchmark results describe
the tested samples and environment. They can serve as a baseline for an
operator's own measurements.

Links after approval: source repository, installation guide, measurement
methodology and public security reporting.
