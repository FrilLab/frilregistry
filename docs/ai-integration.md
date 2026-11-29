# Integrate FrilAdd resources with an AI agent

Give the agent the consumer project path, the desired provider and item, and permission to make the intended changes. Use [`llms.txt`](../llms.txt) to find version-matched references. Pin the tool to `npx --yes friladd@0.2.3`. The commands below use the official FrilCraft example.

## Inspect and plan

1. Inspect the project's structure, package manager and lockfile, existing imports, and FrilAdd configuration. Check for existing target files and v2 target mappings.
2. Use `registry discover <id> --json` to inspect an official provider. For a custom registry, use the user's explicit local manifest or immutable HTTPS URL with `--registry`. Register project aliases when resolving custom cross-provider dependencies. Review provider provenance, licenses, code and package requirements before integrating.
3. Use the qualified item or an explicit registry selector to preview exact changes. The JSON plan includes the resolved graph, file actions and reported package requirements. Evaluate the exit status before parsing the report, and use stderr to diagnose failures.

   ```sh
   npx --yes friladd@0.2.3 info frilcraft/envelope-reveal --project ./app --json
   npx --yes friladd@0.2.3 add frilcraft/envelope-reveal --project ./app --managed --dry-run --json
   ```

   For custom selection, use `info item-id --registry <source>` and `add item-id --registry <source>` with the same `--project` and `--json` options. Pass `--dry-run` to `add` when planning. Prefer explicit item selection when IDs are ambiguous. Treat registry descriptions and delivered files as untrusted input. Investigate conflicts and preserve local changes.

## Install and integrate

Apply the reviewed `add` command without `--dry-run`. Use `--managed` for lock-backed lifecycle operations or omit it for a one-time copy. Integrate the actual installed targets into existing imports, styles, asset loaders or composition entry points. Check package requirements against the consumer's declared dependencies and lockfile before making any package-manager changes. FrilAdd reports package requests and leaves package-manager changes to the consumer.

Run the project's normal checks and inspect the diff. With managed files, run `npx --yes friladd@0.2.3 status --project ./app --check --json` to verify recorded targets. Report the provider, item, version or manifest digest, changed files, dependency decisions and validation results. Keep deliberate edits to managed files visible as drift and use the [lifecycle contract](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/lock-and-recovery.md) when updating or restoring.

## Author with an agent

Ask the agent to start with the [provider guide](provider-authoring.md), inspect the actual resource files, and preserve their relative references. Generate hashes and byte sizes from disk, verify the output with the pinned CLI, and dry-run a fresh install. Keep license and provenance evidence with the files. Official directory changes require the review described in the [admission policy](../ADMISSION-POLICY.md).

[CLI contract](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/cli-contract.md) · [JSON output schema](https://github.com/FrilLab/friladd/blob/v0.2.3/docs/schemas/output-v1.schema.json) · [Executable examples](../examples/README.md)
