# Static directory deployment and operations

## Architecture and status

`registries.json` in this repository is the source of truth. A reviewed commit is validated, copied byte-for-byte into a deployment-only `dist/` directory, and served as a Cloudflare Workers Static Asset. There is no Worker application code, database, R2 bucket, proxy, API, authentication service, contributor URL fetch, or executable provider code. GitHub stores reviewed source and runs CI; Cloudflare serves the static file at `https://registry.frillab.com/registries.json`.

The endpoint is live. Each production deployment verifies the HTTPS response against the reviewed static asset. See the [FrilCraft admission record](admissions/frilcraft.md) for its status history and approval.

Only `registries.json` and `_headers` are copied into `dist/`. The response declares `application/json; charset=utf-8`, `Cache-Control: public, max-age=60, must-revalidate`, `CDN-Cache-Control: public, max-age=60`, and `X-Content-Type-Options: nosniff`. Clients do not keep a stale directory fallback. Ordinary suspension propagation is bounded by the 60-second cache lifetime plus edge propagation; urgent suspensions require a targeted purge of the canonical URL and verification from multiple public resolvers/regions.

## One-time Cloudflare setup

The account owner must confirm that the `frillab.com` zone is managed by the intended Cloudflare account. Set the GitHub Actions variable `CLOUDFLARE_ACCOUNT_ID` and secret `CLOUDFLARE_API_TOKEN` in the `production` environment only after provisioning. The workflow grants GitHub Actions `contents: read` and has no repository write permission.

Confirm that the hostname is unassigned, then create the initial Worker and custom domain once from the reviewed Wrangler configuration. On the reviewed checkout run `npm ci`, `npm run build:static`, then `npx --no-install wrangler deploy --config wrangler.jsonc` interactively with the bootstrap credentials. Creating a new Worker requires Cloudflare Workers product `Admin`; adding its custom domain requires Worker `Editor` plus `Workers Routes Write` scoped to the `frillab.com` zone. This is a privileged, one-time operation. After the Worker and domain exist, use an account-owned API token scoped to edit/deploy only this Worker; do not retain zone route-write permission in the routine deployment token. Cloudflare currently does not support per-Worker roles for custom domains, so verify the exact account/token scope offered before saving the CI secret. Never put a global account key in GitHub.

Configure the `production` GitHub environment to restrict deployment to protected `main`; use an environment reviewer if the account's maintainer policy supports one. Pull requests and pushes to `main` run the separate **Validate static directory** workflow. A maintainer starts **Deploy static directory** manually for protected `main`. The deployment workflow checks duplicate JSON keys, schema and admission policy and builds the static asset before the production job receives Cloudflare credentials. The production job tags the Worker version with the workflow run and attempt, records the Git commit in the version message, and deploys it to all traffic. It verifies that the public response matches the reviewed bytes and required headers within the verification window.

## Release and verification

For an initial deployment, provision the Worker and custom domain using the reviewed `wrangler.jsonc`, then merge the reviewed workflow through repository protections.

1. Confirm **Validate static directory** passed on the reviewed `main` commit you intend to deploy.
2. In GitHub, open **Actions → Deploy static directory → Run workflow**, select `main`, and run the workflow. From the CLI, use `gh workflow run deploy.yml --repo FrilLab/frilregistry --ref main`.
3. Check that the run's commit is the reviewed commit. Record the deployment run and public verification results.

After each deployment, verify the following.

1. `curl -sS -D headers.txt -o registries.json https://registry.frillab.com/registries.json` succeeds without redirects.
2. TLS certificate validation succeeds; status is 200; `Content-Type` is `application/json`; cache headers have the configured 60-second freshness; and response bytes exactly match `registries.json` at the deployed source commit.
3. `/registries.json` returns valid schema-v1 JSON with the reviewed entry status and approval metadata. Verify that an unknown HTTPS path returns 404. Check that HTTP redirects to HTTPS on the canonical host or rejects the request. Record any deviation.
4. `npx --yes friladd@0.2.3 registry discover --json` using the published CLI succeeds from a clean environment. Record the UTC verification time, source commit, validation and deployment runs, response headers, SHA-256 and CLI version in the FrilAdd release record.

Do not mark the domain deployed based only on a successful Wrangler command. Deployment and public HTTPS response verification are separate gates.

On 2026-11-29, the canonical HTTPS endpoint matched reviewed commit `073172a` (SHA-256 `749a481c5616f3255f0e25686218ae5eb4059b0a03725f6379cbda6d036925cc`). HTTPS returned 404 for an unknown path and plain HTTP redirected with 301. Published `friladd@0.2.3` discovered active FrilCraft and installed all three Envelope Reveal files from its reviewed pin.

## Suspension, rollback, and incident response

For a provider suspension, record the maintainer decision on a status-only PR and merge the reviewed change to `status: suspended`. Run the [manual production deployment](#release-and-verification) promptly after validation passes. Discovery shows the suspended status once the deployment is verified. The client blocks new use of a suspended provider through the public directory and does not use stale directory data. Purge only `https://registry.frillab.com/registries.json` through Cloudflare's cache controls when the normal 60-second expiry is too slow. Use a separate, short-lived operator token with only the necessary cache purge permission; never add purge permission to CI's deployment token. Verify the new bytes and status externally and record the time.

To roll back a provider revision, run the update workflow with the previous commit and digest. Record fresh approval against the current baseline and preserve the current status. Use a separate reviewed status PR for reactivation. To revert a directory deployment, submit the prior approved pins through the same reviewed PR process and run the [manual production deployment](#release-and-verification) after validation passes. For an initial admission with no prior pin, suspend the entry to retain its history. Cloudflare Worker versions also support rollback; use that only if the static asset deployment itself is broken, then verify the response. Preserve Git history and incident evidence; never force-push or move provider revisions. For account or domain compromise, suspend affected entries, restrict credentials, involve the FrilLab account owner and follow `SECURITY.md`. Do not redirect clients to a different directory host during an incident.

On Cloudflare outage, public discovery fails closed. Custom/private registry operations and offline status, remove, and exact locked restore remain independent. Report the observed outage and recovery time; do not introduce a public endpoint override or GitHub raw fallback.

## Routine maintenance

Review CI, deployment result, TLS expiry/renewal, domain ownership, response size and cache behavior after directory changes. Periodically verify GitHub branch protection, code owners, Cloudflare token scope, environment protections and emergency cache-purge access. Rotate deployment and incident credentials after maintainer or account changes. FrilAdd remains in maintenance mode after the 0.2.x launch; directory entries are maintained independently and do not require an npm release.
