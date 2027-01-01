# Codex for Open Source application notes

Draft for owner review. The documented program supports core maintainers and
widely used public projects. Applicants outside the usual criteria can
explain the project's role in the ecosystem. The application form asks for
a public GitHub repository. The repository and this application are local.
[Program](https://developers.openai.com/community/codex-for-oss) ·
[Application](https://openai.com/form/codex-open-source-fund/) ·
[Terms](https://learn.chatgpt.com/docs/codex-for-oss-terms)

## Project and proposed use

LogArchFit by ITVERD is a local Python CLI that compares gzip, Zstandard
and LZ4 for log archives. It verifies round-trip restoration, applies
operator-defined resource constraints and emits reviewable reports and
logrotate configuration. Codex assisted the starter and the implementation
and review carried out for the 0.1.0 candidate.

Maintainer use would focus on reviews of file-handling changes, cross-platform
CI triage, dependency and SBOM maintenance, and review of reproducible
benchmarks. Runtime analysis operates offline and uses no paid APIs.

## Technical evidence

- Deterministic fixtures, scripts and [measured comparison](../BENCHMARK_RESULTS.md).
- [Test, package and container evidence](../RELEASE_REVIEW.md) with documented
  platform coverage and constraints.
- Local reports and a configuration renderer that give operators a review
  step before changing logrotate settings.

## Evidence of public benefit

The source, methodology and synthetic demo are prepared for independent
reproduction and bilingual review if published. The project is designed to
help system operators evaluate storage and recovery choices without moving
logs to an external analysis service. Evidence of adoption, an established
ecosystem role and external maintainers awaits a public project history.

## Owner-supplied form fields

| Field | Verified entry |
| --- | --- |
| Applicant contact / account email | |
| Public GitHub profile | |
| Public project repository | |
| Confirmed maintainer role | |
| Evidence of external use or ecosystem importance | |
| OpenAI organization ID and any request for API credits | |
