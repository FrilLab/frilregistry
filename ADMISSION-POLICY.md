# Official provider admission policy

[FrilLab maintainer `mors119` adopted this policy and authorized its branch protections](https://github.com/FrilLab/frilregistry/pull/7#issuecomment-7252913828) on 2026-11-29 at 08:08:39 UTC. It applies to FrilLab-owned official providers while one authorized maintainer is available.

## Official provider admission and revision updates

An official entry requires all of the following before activation:

- One authorized FrilLab human maintainer may approve an initial official admission or revision update. Record the exact provider identity, Git revision, manifest digest, approving GitHub identity, actual UTC approval time, scope, limitations, and approval link in the directory review metadata.
- Required CI checks the catalog format and the recorded human decision. Automated verification supplies evidence only.
- The owner records source ownership, immutable source and manifest identifiers, exact manifest digest, every declared resource path/hash/size, licensing and provenance, and a manual security review. Do not execute provider code during admission.
- Before merge, the authorized maintainer records their explicit decision on the exact admission PR. The decision states the provider ID, repository, reviewed commit, manifest digest and scope using the [approval record format](CONTRIBUTING.md#approve-and-publish). The maintainer merges manually after the required check validates the approval record and passes on the final PR head and all review conversations are resolved. Reconfirm approval if the provider bytes or review scope change.
- An official ID must use the `fril` namespace and match the lower-case name of its FrilLab-owned repository. Consumers remain responsible for evaluating the reviewed source and their dependencies.

## Community-provider path

Community entries require ownership evidence and stricter manual identity, source, security, licensing and provenance review. They may not use the `fril` namespace, claim FrilLab ownership, or impersonate an official provider. CI cannot approve them. FrilAdd requires a consumer to pass `--trust-community REGISTRY_ID` for every add, update, or restore operation that includes that community provider, including transitive dependencies; a lockfile never grants consent. External community admissions remain closed until FrilLab has enough review capacity and the owner explicitly reopens them.

## Controls and trade-offs

The single-maintainer model relies on one person's account security, judgment and availability. Errors, compromise or absence can affect both provider admission and incident response.

The active [`main` ruleset](https://github.com/FrilLab/frilregistry/rules/28246593) requires pull requests, the strict `validate` check from GitHub Actions, linear history, and conversation resolution. It prohibits bypass, force pushes and branch deletion. GitHub requires zero approving reviews and leaves code-owner review and last-push approval disabled. Repository auto-merge is disabled. Check the effective settings before merging an admission.

Keep unapproved candidates suspended. When a second authorized maintainer becomes available, restore independent review and require one code-owner approval before further admissions or revision updates. Community admissions remain closed until FrilLab explicitly reopens them under the stricter review standard.
