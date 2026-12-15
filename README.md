# FrilRegistry

FrilRegistry manages provider discovery, registration, verification and reviewed revision changes for FrilAdd. The public directory is static JSON. Consumers use the versioned directory contract documented in [the catalog schema](schema.json) and the [FrilAdd v0.2.3 public directory contract](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/public-registry.md).

**Current version: [v0.1.1](https://github.com/FrilLab/frilregistry/releases/tag/v0.1.1).** [Changelog](CHANGELOG.md) · [Release policy](docs/releases.md)

## For developers

Start with the [provider authoring guide](docs/provider-authoring.md) and [executable examples](examples/README.md). Publish reusable source, UI or assets through an independent registry with FrilAdd 0.2.3. Independent registries need no directory admission.

## For AI agents

Use the [AI integration guide](docs/ai-integration.md) and [`llms.txt`](llms.txt) for version-matched contracts, schemas and examples. Inspect registry metadata, preview an install in JSON, and integrate the returned files into the existing project.

## Official providers

The production catalog lists [FrilCraft](admissions/frilcraft.md), a FrilLab-owned official provider. Its listing pins the reviewed source revision and exact manifest digest under the [official provider admission policy](ADMISSION-POLICY.md).

## Distribution architecture

`FrilAssets → FrilAdd → FrilCraft → FrilAdd → FrilStudio / FrilRemotion / Games`

| Project | Responsibility |
| --- | --- |
| FrilAssets | First-party provider of static assets and reusable resource data. Directory admission awaits its FrilAdd provider manifest. |
| FrilCraft | First-party provider of reusable components, animations, interactions and scenes. Its reviewed directory revision is active. |
| FrilRegistry | Directory discovery, provider registration, validation and reviewed revision management. |
| FrilAdd | Provider-neutral CLI for verified resource distribution. Consumers can also install assets directly. |
| FrilStudio, FrilRemotion and games | Downstream consumers of reusable resources. |

## Submit an entry

FrilLab maintainers use the [contribution checklist](CONTRIBUTING.md) for official admissions and revision updates. Community admissions are closed. Consumers can configure [independent custom registries](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/public-registry.md) without a directory listing. Review records describe the scope of the review for specific pinned bytes. Consumers remain responsible for reviewing the code and dependencies they install.

Maintainers prepare evidence and draft PRs with the registration and revision-update workflow, then merge reviewed changes to `registries.json` into protected `main` and run the production deployment manually. Suspension blocks new use through the public directory and preserves existing consumer files. See [deployment and operations](DEPLOYMENT.md) for verification, suspension and rollback.

## Canonical endpoint

The fixed production endpoint is:

`https://registry.frillab.com/registries.json`

Public discovery uses this fixed HTTPS endpoint. The [production deployment](https://github.com/FrilLab/frilregistry/actions/runs/46243662957) verified the response against the deployed commit. Maintain separate evidence for provider admission, live deployment and consumer qualification.

## Roadmap

- v0.1.1 covers reviewed provider proposals and developer and AI onboarding for FrilAdd v0.2.3. [Changelog](CHANGELOG.md)
- v0.1.2 adds discovery pages for providers and resources from approved immutable snapshots. [Public Explorer](https://github.com/FrilLab/frilregistry/issues/5)
- v0.2 Provider Portal is deferred pending demand and a separate decision. [Provider Portal](https://github.com/FrilLab/frilregistry/issues/6)

## License

FrilRegistry's original software and documentation are licensed under the [MIT License](LICENSE). Third-party material and provider-owned resources retain their own licenses and notices. Listing or approval in the directory does not relicense a provider's content or establish redistribution rights. Review the license and provenance at the exact provider revision before use.
