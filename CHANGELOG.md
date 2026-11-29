# Changelog

FrilRegistry versions follow the [release policy](docs/releases.md).

## v0.1.1

- Added developer and AI onboarding, a [provider authoring guide](docs/provider-authoring.md), an [AI integration guide](docs/ai-integration.md), and [`llms.txt`](llms.txt).
- Added [executable examples](examples/README.md) for source, UI, binary assets with companion files, cross-provider dependencies, and generation from per-resource manifests. CI verifies and installs them using published `friladd@0.2.3`.
- Added reviewed official provider registration and revision proposals, with automated evidence and a recorded human approval gate. [Provider proposal workflow PR](https://github.com/FrilLab/frilregistry/pull/9)
- Established [`VERSION`](VERSION) and a formal release process. The deployed public directory retains its schema and active FrilCraft pin.

Compatibility uses FrilAdd v0.2.3 and its Registry v1/v2 and public directory v1 contracts. The npm CLI requires Node.js 18+.

## v0.1.0 (historical foundation)

- Established the static public directory, schema, validation and deployment.
- Established the official admission policy, reviewed FrilCraft registration, and the suspension and rollback process.

v0.1.0 identifies the historical foundation. v0.1.1 is the first formal GitHub release.
