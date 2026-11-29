# Contributing registry entries

FrilLab maintainers use the [official provider admission policy](ADMISSION-POLICY.md) for admissions and revision updates. Community admissions are closed. Independent custom registries can be configured directly in FrilAdd.

Include all of the following in the issue/PR:

- Stable lower-case ID and requested tier.
- Official IDs must start with `fril` and match the lower-case name of the FrilLab-owned source repository. Community IDs must not start with `fril` and cannot use a FrilLab-owned repository.
- Proof that the publisher controls the source repository (for official entries, use the corresponding FrilLab-owned repository).
- Canonical repository URL and a full immutable Git commit ID.
- Registry manifest URL at that exact commit and SHA-256 of its exact bytes.
- File paths, SHA-256 hashes, declared sizes where available, and confirmation that all paths stay inside the repository.
- License and provenance for every declared file.
- Security review notes covering scripts, network access, generated code, and dependency requirements. FrilAdd does not execute provider code or install packages.
- Suspension/replacement contact through GitHub.

Maintainer admission procedure:

1. Confirm publisher and source-repository ownership independently.
2. Inspect the exact immutable manifest and all declared files; recalculate their hashes and check path safety.
3. Review the license and provenance and record the review scope and limitations.
4. Confirm the ID does not impersonate a reserved official namespace and no existing identity/source is shadowed.
5. Record the human approval of the exact revision and digest with the approving GitHub identity, UTC time, scope and limitations. Link the attributable approval from the directory's review metadata.
6. Merge manually through a PR to protected `main` after human approval, passing required GitHub Actions `validate`, and resolution of all review conversations.
7. Apply the same checks and record a fresh approval whenever the provider revision or manifest digest changes. Keep a candidate suspended while approval is pending. Use a reviewed status change for suspension and preserve the pinned identity and history.

CI validates local JSON, schema constraints and static URL form. Human review covers provider ownership, exact pinned bytes, provenance and security scope. Community consent rules apply to any community entries supported by the client if admissions reopen.
