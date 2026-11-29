# FrilAdd public registry directory

This repository is the separately maintained static directory for FrilAdd public discovery. It is data only: there is no backend, database, account system, or dynamic registration API. Consumers use the versioned directory contract documented in `schema.json` and in the FrilAdd [public directory protocol](https://github.com/FrilLab/friladd/blob/main/docs/public-registry.md).

The production catalog lists [FrilCraft](admissions/frilcraft.md), a FrilLab-owned official provider. Its listing pins the reviewed source revision and exact manifest digest under the [official provider admission policy](ADMISSION-POLICY.md).

## Submit an entry

FrilLab maintainers use the [contribution checklist](CONTRIBUTING.md) for official admissions and revision updates. Community admissions are closed. Consumers can configure [independent custom registries](https://github.com/FrilLab/friladd/blob/main/docs/public-registry.md) without a directory listing. Review records describe the scope of the review for specific pinned bytes. Consumers remain responsible for reviewing the code and dependencies they install.

Maintainers publish reviewed changes to `registries.json` through protected `main`. Suspension blocks new use through the public directory and preserves existing consumer files. See [deployment and operations](DEPLOYMENT.md) for verification, suspension and rollback.

## Canonical endpoint

The fixed production endpoint is:

`https://registry.frillab.com/registries.json`

Public discovery uses this fixed HTTPS endpoint. The [production deployment](https://github.com/FrilLab/frilregistry/actions/runs/46123431201) verified the response against the deployed commit. Maintain separate evidence for provider admission, live deployment and consumer qualification.
