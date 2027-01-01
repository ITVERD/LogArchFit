# Security

Run LogArchFit as an ordinary user in an environment where it may read the
selected input. The Python CLI performs local analysis and renders reports to
stdout. It restores only archives produced by its own codec invocation.
Use stable input files and trusted benchmark JSON when making decisions.

Send security findings privately to the project owner using the channel
through which you received this candidate. Include the version and minimal
steps using synthetic content. The public reporting contact is pending owner
approval. Avoid publishing logs, paths, credentials or sensitive reproductions.

See [methodology](docs/METHODOLOGY.md) for timeouts, path checks, temporary-file
handling and limitations of sample resource estimates.
