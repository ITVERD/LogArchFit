# Publishing 0.1.0 after approval

The intended repository is `ITVERD/logarchfit`. Owner approval is recorded
separately for source, Python distributions, containers and announcement
channels. The local validation and artifacts are available in the
[release review](RELEASE_REVIEW.md).

1. Verify the approved Git source revision and distribution hashes. The tag
   `v0.1.0` must resolve to the build revision or a reviewed documentation-only
   descendant with byte-identical Python distributions. The release review
   lists each built source revision and the tested evidence revision.
2. On GitHub, restrict release-tag creation and changes to release maintainers.
   Enable private vulnerability reporting and protect the default branch.
   Configure the `pypi` environment so that only release tags may deploy.
   Where available, require an independent reviewer and prevent self-review.
   Access to workflow editing is part of the publisher trust boundary.
3. Register a pending Trusted Publisher on PyPI for the project `logarchfit`,
   organization `ITVERD`, repository `logarchfit`, workflow file
   `publish-pypi.yml` and environment `pypi`. See
   [PyPI setup](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
   and [publisher security guidance](https://docs.pypi.org/trusted-publishers/security-model/).
4. Dispatch the workflow on the approved tag with the default `publish: false`
   for review. The build job has read-only repository access. It checks the
   tag against the actual distribution version, runs the test and audit gates,
   builds twice, and smoke-installs via pip and pipx.
5. Download both artifacts and run `sha256sum --strict -c SHA256SUMS`
   from the directory containing the wheel and sdist. Compare the output
   with the approved local hashes and inspect `SOURCE_COMMIT`.
6. For an approved PyPI release, explicitly dispatch the same tag with
   `publish: true`. The environment-gated job checks the hashes and revision
   and then grants OIDC to the pinned PyPA publisher. Its dist directory
   contains only the wheel and sdist. PyPA attestations are generated at
   upload through Trusted Publishing as described in
   [PyPI attestation documentation](https://docs.pypi.org/attestations/producing-attestations/).
7. Verify the published version and SHA-256 on PyPI against the approved
   manifest. Test a new installation from the index. Review container
   distributions separately per platform against their SBOMs and hashes.

## Build evidence

`scripts/package-check.sh` produces `SHA256SUMS` and records a supplied
`SOURCE_REVISION` in `SOURCE_COMMIT`. For local build provenance, export
an approved Git tree to a clean directory, set `SOURCE_REVISION` to the
commit used for that export, and run the script there. The image build gets
the same revision through the `SOURCE_REVISION` OCI build argument. Preserve
the image ID, compressed archive SHA-256, native component inventory and OS
package revision together. Evidence-only Git commits document results after
the code build and are referenced separately in the release review.

## Containers in GHCR

The [container publishing workflow](../.github/workflows/publish-ghcr.yml)
starts on new stable tags. To publish an existing tag, run it from `main`
with the tag as input.

```sh
gh workflow run publish-ghcr.yml --repo ITVERD/LogArchFit --ref main -f tag=v0.1.0
```

The workflow checks out the release commit on native amd64 and arm64 runners.
Both must pass application tests, smoke tests and the container security gate
before the audited image archives can be published. SPDX and CycloneDX SBOMs
are available as workflow artifacts. The publish job uses `GITHUB_TOKEN`.
Versioned tags are stable releases. `latest` follows the newest stable Git tag.

For the first publication, the package administrator may need to open
[the package page](https://github.com/orgs/ITVERD/packages/container/package/logarchfit),
select **Package settings → Danger Zone → Change visibility → Public**,
and confirm. Then re-run the failed anonymous verification job. The job
pulls both platform manifests and layers with an empty Docker credential store.
