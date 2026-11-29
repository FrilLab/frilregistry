# FrilRegistry releases

[`VERSION`](../VERSION) is the canonical FrilRegistry release version. FrilRegistry uses SemVer with a `v` prefix on Git tags. During 0.x, use patch releases for compatible documentation, maintenance and workflow changes, and minor releases for larger milestones or breaking changes. Document compatibility changes in [CHANGELOG.md](../CHANGELOG.md). FrilAdd and the directory and manifest schemas have independent versions. Routine provider admissions, revision updates and status changes can deploy from reviewed `main` without a FrilRegistry release.

## Release procedure

1. Update `VERSION`, the changelog and the README release reference in a focused PR. Verify the examples against the pinned published FrilAdd CLI. Merge through the required PR checks.
2. Record the full merged `main` commit and confirm the validation and deployment workflows passed for that commit. Verify the live HTTPS catalog bytes against that commit and check discovery with the pinned CLI. [Deployment verification](../DEPLOYMENT.md#release-and-verification)
3. Obtain explicit authorization from a FrilLab maintainer for that version and commit. Create and push an annotated `v<version>` tag at the verified commit. Publish its GitHub Release with the changelog summary, CLI compatibility, documentation links, and known limitations.
4. Check that the published release resolves to the annotated tag and verified commit. Keep the release tag immutable.

FrilRegistry releases are published on GitHub. The historical v0.1.0 foundation is recorded in the changelog.
