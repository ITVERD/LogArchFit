# Security

Run LogArchFit as an ordinary user in an environment where it may read the
selected input. The Python CLI performs local analysis and renders reports to
stdout. It restores only archives produced by its own codec invocation.
Use stable input files and trusted benchmark JSON when making decisions.

Before the public repository opens, report suspected vulnerabilities privately
to the owner through the channel used to receive this release candidate.
Once GitHub private vulnerability reporting is enabled, use the repository's
Security tab and its **Report a vulnerability** option. Include version,
platform and minimal reproduction with synthetic input. Keep logs, secrets
and private paths out of public issues.

See [methodology](docs/METHODOLOGY.md) for timeouts, path checks, temporary-file
handling and limitations of sample resource estimates.
