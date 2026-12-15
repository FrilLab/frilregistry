# Official provider registration and updates

Use the [official provider submission form](https://github.com/FrilLab/frilregistry/issues/new?template=registry-submission.yml) and follow the [admission policy](ADMISSION-POLICY.md). Community admissions are closed. Providers must use a public FrilLab repository with a lower-case matching ID in the `fril` namespace. Submit the full commit, manifest path and SHA-256, license path, repository control evidence, file-by-file licensing and provenance, and reason for the change.

## Prepare a draft

1. From protected `main`, an authorized maintainer runs **Prepare official provider PR** in GitHub Actions. Select `register` for an unused ID or `update` for an existing official provider. Copy the reviewed form fields into the dispatch inputs. Enter repository-relative paths and the local submission issue number.
2. Inspect the verification report under `admissions/proposals/<id>.json` and compare it with the workflow artifact. The verifier confirms the FrilLab organization owns the public repository and the exact commit is reachable from its default branch. It checks pinned raw bytes against regular Git blobs and runs `friladd registry verify` from pinned npm package `friladd@0.2.3` over staged local files. The report records the manifest, license, source paths, Git blobs, SHA-256 hashes, observed byte counts and v2 license and dependency metadata. The verifier uses fixed GitHub HTTPS hosts, public IPs, bounded downloads and direct TLS. It rejects redirects and sends no credentials to provider endpoints.
3. Review licensing, redistribution rights, provenance and source safety for all declared files at the exact pin. Use the submission to resolve third-party and generated source provenance. Inspect v2 dependency IDs, versions and manifest digests against the reviewed snapshots that consumers will use. A dependency declaration cannot register or promote another provider. When moving a dependency provider's pin, check current dependents. If both pins must move together, combine the verified reports and catalog changes in one PR and record a separate approval comment for each provider.
4. Review the proposed pins against current `main`. The generated draft adds only evidence. A new candidate starts suspended in the report. Updates carry forward the current status, including suspension. Changes to the prior pin or status require fresh evidence against the new baseline.

For FrilAssets, submit the provider manifest once it has portable paths, hashes, sizes where required, and reviewed license and provenance for the offered static resources. Asset metadata in the repository can support the provenance record. The catalog currently lists FrilCraft alone.

## Approve and publish

1. Prepare the final entry using the report's candidate pins. For registration, add display name, description, `publisher: github:FrilLab`, `tier: official`, and the explicitly approved status. For an update, retain its identity and current status. Suspend or reactivate through a separate status PR.
2. An authorized human posts an unedited fenced JSON comment on the exact PR. Use `null` for `before` on registration. For other changes, use the current entry's six pin fields for `before`. Use the same six fields for `after`, including the intended status. Describe the exact review scope and limitations as single-line text.

   ````text
   ```json
   {
     "decision": "approve",
     "before": null,
     "after": {
       "id": "<id>",
       "repository": "<canonical repository URL>",
       "registryUrl": "<pinned manifest URL>",
       "reviewedRevision": "<full Git commit>",
       "manifestSha256": "<manifest SHA-256>",
       "status": "active"
     },
     "scope": "<ownership, pinned bytes, licensing, provenance and source review scope>",
     "limitations": "<review exclusions>"
   }
   ```
   ````

3. In `registries.json`, record the approving GitHub login in `review.reviewer`, the comment's actual UTC `created_at` in `review.reviewedAt`, and `Approval: <PR comment URL> | Scope: <scope> | Limitations: <limitations>` in `review.notes`. Keep the catalog sorted by ID. Commit the resulting catalog diff to the draft. If a pin, status or scope changes, get a new approval and update the record.
4. Mark the PR ready. Check that approval matches the exact entry, required `validate` passes on the final head, and all conversations are resolved. Merge manually to protected `main`. After validation passes on `main`, run and verify the [manual production deployment](DEPLOYMENT.md#release-and-verification). The report and approval persist in PR and Git history.

## GitHub permissions and recovery

- In **Settings → Environments → provider-proposals**, set **Deployment branches and tags** to **Selected branches and tags**. Add a single **Branch** rule for `main` with no tag rules. Add `PROVIDER_PR_TOKEN` under this environment's **Environment secrets**. Only the draft job uses it. [GitHub environment setup](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- Use a short-lived fine-grained personal access token with resource owner **FrilLab**, repository access **Only select repositories → frilregistry**, and repository permissions **Contents → Read and write** (push proposal branch), **Pull requests → Read and write** (find or create draft), and implicit **Metadata → Read-only**. Leave every other permission unset. Keep the built-in Actions PR creation and approval setting disabled. The scoped token allows the draft to trigger normal PR validation. [GitHub workflow triggers](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
- The workflow checks dispatch and retry actors against the global CODEOWNERS rule, which lists the current authorized individual maintainers. Update that list and restore independent review under the admission policy when a second maintainer becomes available. The read-only PR check matches the catalog change to the approving maintainer's comment on that PR.
- Re-run failed jobs for transient errors. A matching open draft is reused and a matching orphan branch can resume after a failed PR create. If evidence differs or the orphan is stale, inspect it and close any superseded draft before deleting its proposal branch and dispatching again. Preserve the closed PR as history. Avoid force-pushing proposal branches.
- A credential-free verifier can be run from a fresh checkout of protected `main` with `npm ci --ignore-scripts`. Set `PROVIDER_REQUEST` to JSON with the seven dispatch fields as strings, then run `python3 scripts/provider-proposal.py /tmp/provider-evidence.json node_modules/.bin/friladd`. A maintainer can open the draft with existing GitHub CLI authentication using `python3 scripts/open-provider-pr.py /tmp/provider-evidence.json` from that disposable checkout. The script creates its proposal commit on a detached HEAD.
