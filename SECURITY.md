# Security policy

Admission review covers identity, provenance, license, manifest bytes, declared paths and hashes, and security findings for the exact pinned source. Consumers are responsible for reviewing their installed code, build configuration and dependencies. The approval record states its scope and limitations.

Keep credentials, private URLs and executable validation workflows out of submissions. PR validation uses a read-only repository token and checks local files. Human admission review uses static inspection of the pinned source and supporting evidence from prior consumer checks.

For a suspected malicious entry or directory compromise, use GitHub's private vulnerability reporting for this repository when available. If private reporting is unavailable, contact a FrilLab repository maintainer through GitHub before publishing details. Maintainers should suspend an affected entry promptly, preserve its Git history, investigate immutable provenance, and publish a reviewed correction or rollback.

Use the [FrilLab reporting fallback](https://github.com/FrilLab/.github/blob/main/SECURITY.md) if you cannot reach a maintainer privately. Follow the [deployment runbook](DEPLOYMENT.md#suspension-rollback-and-incident-response) for incident handling.
