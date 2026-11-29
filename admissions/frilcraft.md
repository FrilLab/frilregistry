# FrilCraft admission record

FrilLab maintainer `mors119` approved the exact FrilCraft revision on 2026-11-29 at 08:08:39 UTC under the single-maintainer policy. The approval covers the scope below. Independent second-maintainer review did not occur. [Attributable maintainer decision](https://github.com/FrilLab/frilregistry/pull/7#issuecomment-7252913828)

| Field | Approved value |
| --- | --- |
| Provider | `frilcraft` |
| Tier | `official` |
| Repository | [FrilLab/frilcraft](https://github.com/FrilLab/frilcraft) |
| Publisher | `github:FrilLab` |
| Git revision | [`a5e57a4cda0a12c4dcce906ea98d20a94f1346a5`](https://github.com/FrilLab/frilcraft/commit/a5e57a4cda0a12c4dcce906ea98d20a94f1346a5) |
| Manifest | [Pinned `registry.json`](https://raw.githubusercontent.com/FrilLab/frilcraft/a5e57a4cda0a12c4dcce906ea98d20a94f1346a5/registry.json) |
| Manifest SHA-256 | `963bbf8bdb7078921bc24bec1523e90d77a50e1b6f4489e44c841be0f581cc22` |

## Review scope

The review verified FrilLab ownership, the immutable Git revision, the exact 967-byte Registry v1 manifest, both registry schemas, every declared source and destination path, the three artifact SHA-256 digests and observed byte counts, and the FrilLab MIT license. HTTPS artifact bytes matched the pinned Git blobs. The manifest declares no byte counts. The full artifact table is in the [qualification report](https://github.com/FrilLab/frilregistry/pull/7).

Static review covered the installed React component, its re-export and license. The component uses local state, Tailwind CSS v4 utilities and a consumer callback. The consumer supplies React, React DOM, `cn` and Tailwind CSS v4. The declared source contains no scripts, network or process access, or dynamic evaluation. Admission used static inspection and existing tests of installation and consumer behavior at this revision. The review excludes consumer dependency internals, build configuration, callbacks, other repository files and other revisions. [FrilCraft consumer CI](https://github.com/FrilLab/frilcraft/actions/runs/42613547307) · [FrilAdd 0.2.1 qualification](https://github.com/FrilLab/friladd/issues/43#issuecomment-7240923837)

## Directory history

- [PR #1](https://github.com/FrilLab/frilregistry/pull/1) added FrilCraft as a suspended candidate with preliminary review metadata.
- [PR #3](https://github.com/FrilLab/frilregistry/pull/3) activated it before the admission documentation was reconciled. The PR contained no attributable independent approval.
- [PR #7](https://github.com/FrilLab/frilregistry/pull/7) restored suspension and recorded the later, explicit approval for this exact revision. [PR #8](https://github.com/FrilLab/frilregistry/pull/8) restored active status using that approval and preserved the earlier record in Git history.
