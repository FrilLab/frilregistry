# Author a FrilAdd registry

Use `npx --yes friladd@0.2.3` for the commands in this guide. The [FrilAdd v0.2.3 CLI contract](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/cli-contract.md) defines the supported behavior.

## Choose a distribution path

- **Custom registry.** Publish a manifest and its files together, then share the manifest's HTTPS URL or a local checkout. Consumers can pass the source directly or register a project alias. Independent registries need no FrilRegistry admission.
- **Official registry.** FrilAssets and FrilCraft are FrilLab's first-party providers. FrilCraft is active in the public directory. FrilAssets is pending admission. FrilStudio and FrilRemotion consume resources. Official admission and every revision update require a recorded human FrilLab maintainer review and passing required CI on a PR to protected `main`. Community admission is closed. [Official contribution process](../CONTRIBUTING.md) · [Admission policy](../ADMISSION-POLICY.md)

| File | Purpose |
| --- | --- |
| [`registries.json`](../registries.json) | FrilRegistry's discovery directory. Each entry points to a provider manifest and records its reviewed revision and digest. [Directory contract and schema](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/public-registry.md) |
| `registry.json` | Provider manifest consumed by FrilAdd. It lists installable items and their files. |
| [Per-resource metadata](../examples/generated/resources/) | Optional authoring inputs. The example keeps one item per file and generates the provider manifest. Choose a layout that fits your repository. |

## Write the provider manifest

| Format | Required fields | Canonical references |
| --- | --- | --- |
| v1 | Registry `schemaVersion: 1`, `name`, `items`. Each item has `name`, `description`, `files`. Each file has `source`, `target`, `sha256`. | [Format](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/registry-format.md) · [Schema](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/schemas/registry-v1.schema.json) · [Source example](../examples/source/registry.json) |
| v2 | Registry `schemaVersion: 2`, stable provider `id`, `name`, `items`. Each item has `id`, exact SemVer `version`, `kind`, `files`. Each file adds `size` to the v1 file fields. | [Format](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/registry-v2.md) · [Schema](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/schemas/registry-v2.schema.json) · [UI example](../examples/ui/registry.json) |

V2 kinds are `component`, `asset`, `material`, `texture`, `image`, `environment`, `animation`, `composition`, and `other`. V2 supports optional descriptions, tags, license metadata, registry dependencies and npm package requirements. Both formats distribute files from any language or framework.

- Resolve `source` from the manifest's directory and `target` from the consumer project root. Use portable, slash-separated relative paths. Preserve relative relationships between companion files, such as a stylesheet and the image it references. Consumers can prefix v2 targets with [a target map](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/registry-v2.md#target-mapping).
- Compute SHA-256 and v2 byte size from the exact bytes you will serve, including line endings. For example, run `shasum -a 256 path/to/file` and `wc -c < path/to/file`. Use lowercase hex for v2 hashes. Use `registry verify --json` to obtain the digest of the manifest itself.
- Confirm redistribution rights for every file. Keep the license text, attribution and provenance alongside the source, including upstream URLs and revisions or how you generated an asset. Include required notices in the installed files. V2 can also declare `license.id` and `license.notice`, where the notice names a listed source file. See the [binary asset example](../examples/asset/registry.json).

## Pin versions and requirements

- Each v2 snapshot offers one exact version per item ID. A registry dependency specifies `providerId`, `itemId` and an exact `version`. Include the literal dependency manifest's `manifestSha256` for another provider. Omit it for an item in the same manifest.
- Register both custom provider snapshots in the consumer project before resolving their graph. Use the manifest ID in the dependency, and the chosen alias in a command such as `add example-helpers/pixel-badge`. Share the dependency snapshot URL along with the root registry URL. See the [cross-provider example](../examples/README.md#cross-provider-dependency).
- Use v2 `packages` with npm `name`, `spec` and `kind` (`runtime`, `peer` or `dev`). A spec is exact SemVer or a single caret or tilde spec. FrilAdd reports package requirements and compatibility conflicts. Consumers review and install any packages with their project's package manager. [Package example](../examples/generated/resources/class-names.json)

## Generate, verify and publish

1. For a larger registry, keep one authoring manifest per resource and generate a deterministic `registry.json`. The [generator example](../examples/README.md#generate-from-individual-resource-manifests) reads metadata in sorted order and computes file hashes and sizes. Commit the output and check that CI can reproduce it.
2. Verify locally, then preview installation into a scratch project from your provider checkout.

   ```sh
   npx --yes friladd@0.2.3 registry verify --registry ./registry.json --json
   project=$(mktemp -d)
   npx --yes friladd@0.2.3 add your-item --registry ./registry.json --project "$project" --dry-run --json
   ```

   Use project registrations for custom cross-provider graphs. `registry verify` checks declared files and their integrity. A dry run also checks dependency resolution and destination conflicts. Run your usual build or rendering checks on the installed result as appropriate. [Provider validation](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/provider-validation.md)
3. Publish `registry.json` and its source files over HTTPS at an immutable revision, for example under a full Git commit. Keep artifact requests on the manifest's HTTPS origin and preserve the declared relative paths. Run the same verification against the published manifest URL and compare its digest with the local result. Share the immutable URL and digest with consumers.
4. For updates, publish a new immutable snapshot and bump the version of changed v2 items. Keep prior snapshots available for exact restore. Recheck and adjust dependent versions and manifest digests when adopting a new dependency snapshot. Official providers submit their new commit and digest through the [reviewed revision process](../CONTRIBUTING.md).

## Install in a consumer project

Run from the project root. Replace the sample custom URL and item with your provider's published values.

```sh
npx --yes friladd@0.2.3 registry add my-tools https://example.com/releases/1.0.0/registry.json
npx --yes friladd@0.2.3 add my-tools/your-item --managed

npx --yes friladd@0.2.3 registry discover frilcraft --json
npx --yes friladd@0.2.3 add frilcraft/envelope-reveal --managed --dry-run --json
npx --yes friladd@0.2.3 add frilcraft/envelope-reveal --managed
```

Use `--registry` with a local path or HTTPS URL to select a custom manifest directly. Omit `--managed` for a one-time copy. Managed installations record ownership and provenance in `friladd.lock.json`. To adopt a custom v2 update, preview `update my-tools/your-item --registry <new-immutable-url> --version <exact-version> --dry-run --json`, review the plan, then apply it. [CLI contract](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/cli-contract.md) · [AI integration](ai-integration.md)
