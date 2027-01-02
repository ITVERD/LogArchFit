# Codex for Open Source application notes

Draft for owner review after the first public release. The application asks
for a public profile, a public repository and an attested maintainer role.
[Application](https://openai.com/form/codex-for-oss/) ·
[Program](https://developers.openai.com/community/codex-for-oss) ·
[Terms](https://developers.openai.com/codex/codex-for-oss-terms)

| Application field | Entry |
| --- | --- |
| First name and last name | Applicant enters their own name in the form. |
| Email | Applicant enters the email linked to their ChatGPT account. |
| Public profile URL | Applicant selects their own publicly accessible profile. |
| Public repository URL | [ITVERD/LogArchFit](https://github.com/ITVERD/LogArchFit) |
| Primary or core maintainer | Applicant selects their confirmed role. |

## Project and proposed use

LogArchFit by ITVERD is an Apache-2.0 Python CLI at its first public release.
It compares gzip, Zstandard and LZ4 locally, verifies that each measured archive
restores byte for byte, and ranks profiles under operator-defined resource
limits. Operators can review JSON and CSV reports and generate a draft
logrotate policy. Codex assisted the prototype, implementation, review and
release preparation.

The proposed maintainer work covers file-handling and subprocess changes,
cross-platform CI, maintenance of dependency inventories and SBOMs, and
benchmark reproducibility. Adoption and external-maintenance figures have
not been verified.

## Public evidence

- [GitHub release v0.1.0 and distribution assets](https://github.com/ITVERD/LogArchFit/releases/tag/v0.1.0).
- [LogArchFit 0.1.0 on PyPI](https://pypi.org/project/logarchfit/0.1.0/).
- [Synthetic demo](https://github.com/ITVERD/LogArchFit/blob/v0.1.0/docs/DEMO.md) and [measured comparison](https://github.com/ITVERD/LogArchFit/blob/v0.1.0/docs/BENCHMARK_RESULTS.md).
- [Release CI](https://github.com/ITVERD/LogArchFit/actions/runs/53192725631) and [release review](https://github.com/ITVERD/LogArchFit/blob/v0.1.0/docs/RELEASE_REVIEW.md).

The owner reviews the current terms and submits the form from their account.
