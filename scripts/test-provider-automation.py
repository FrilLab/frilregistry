#!/usr/bin/env python3
"""Exercise provider automation without touching GitHub or publishing directory changes."""

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

proposal = import_module("provider-proposal")
review = import_module("provider-review")
draft = import_module("open-provider-pr")
ROOT = Path.cwd()
CLI = str(ROOT / "node_modules/.bin/friladd")
ENTRY = {
    "id": "frilcraft", "repository": "https://github.com/FrilLab/frilcraft", "tier": "official",
    "registryUrl": f"https://raw.githubusercontent.com/FrilLab/frilcraft/{'0' * 40}/registry.json",
    "reviewedRevision": "0" * 40, "manifestSha256": "0" * 64, "status": "active",
}
DIRECTORY = json.dumps({"schemaVersion": 1, "registries": [ENTRY]}).encode()
REQUEST = {
    "operation": "update", "provider_id": "frilcraft", "revision": "1" * 40,
    "manifest_path": "registry.json", "manifest_sha256": "2" * 64,
    "license_path": "LICENSE", "issue_number": "4",
}


class ProviderAutomation(unittest.TestCase):
    def test_request_and_identity(self):
        proposal.check_request(REQUEST)
        for key, value in (("provider_id", "community"), ("revision", "main"),
                           ("manifest_sha256", "invalid"), ("issue_number", "4;echo"),
                           ("manifest_path", "https://127.0.0.1/x"), ("license_path", "../LICENSE")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                proposal.check_request({**REQUEST, key: value})
        directory = proposal.read_json(DIRECTORY)
        with self.assertRaises(ValueError):
            proposal.candidate_entry(directory, {**REQUEST, "operation": "register"}, "FrilLab/frilcraft")
        with self.assertRaises(ValueError):
            proposal.candidate_entry(directory, REQUEST, "other/frilcraft")
        suspended = {"registries": [{**ENTRY, "status": "suspended"}]}
        _, candidate = proposal.candidate_entry(suspended, REQUEST, "FrilLab/frilcraft")
        self.assertEqual(candidate["status"], "suspended")

    def test_verification_rejects_forged_ownership_and_private_dns(self):
        with tempfile.TemporaryDirectory() as work:
            report = Path(work, "report.json")
            fake_owner = {"login": "SomebodyElse", "type": "Organization"}
            with patch.object(proposal.Path, "read_bytes", return_value=DIRECTORY), patch.object(
                proposal, "api", return_value={"full_name": "SomebodyElse/frilcraft", "owner": fake_owner}
            ), self.assertRaisesRegex(ValueError, "FrilLab-owned"):
                proposal.prepare(REQUEST, report, CLI)
            self.assertFalse(report.exists())
        with patch.object(proposal.socket, "getaddrinfo", return_value=[(None, None, None, None, ("127.0.0.1", 443))]):
            with self.assertRaisesRegex(ValueError, "public addresses"):
                proposal.public_address(proposal.RAW)

    def test_v2_verification_and_dependency_install(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            license_path = root / "LICENSE"
            license_path.write_text("Fixture license\n")
            asset = root / "asset"
            asset.mkdir()
            binary = b"fixture binary\x00"
            (asset / "model.bin").write_bytes(binary)
            (root / "component.txt").write_text("fixture component")
            def digest(data):
                return hashlib.sha256(data).hexdigest()

            def source(base, path):
                data = (base / path).read_bytes()
                return {"source": path, "target": path, "sha256": digest(data), "size": len(data)}
            asset_manifest = json.dumps({
                "schemaVersion": 2, "name": "frilassets", "id": "frilassets",
                "items": [{"id": "model", "version": "1.0.0", "kind": "asset",
                           "files": [source(asset, "model.bin")]}],
            }).encode()
            (asset / "registry.json").write_bytes(asset_manifest)
            edge = {"providerId": "frilassets", "itemId": "model", "version": "1.0.0",
                    "manifestSha256": digest(asset_manifest)}
            file = source(root, "component.txt")
            manifest = {"schemaVersion": 2, "name": "frilcraft", "id": "frilcraft",
                        "items": [{"id": "component", "version": "1.0.0", "kind": "component",
                                   "files": [file], "dependencies": [edge]}]}

            def verify():
                data = json.dumps(manifest).encode()
                (root / "registry.json").write_bytes(data)

                def stage(path, limit):
                    data = (root / path).read_bytes()
                    self.assertLessEqual(len(data), limit)
                    return {"path": path, "size": len(data), "sha256": digest(data)}

                return proposal.verify_manifest(root, {**REQUEST, "manifest_sha256": digest(data)}, stage, CLI)

            self.assertEqual(verify()["dependencies"], {"component": [edge]})
            for key, value in (("source", "../component.txt"), ("size", 1), ("sha256", "a" * 64)):
                with self.subTest(key=key), patch.dict(file, {key: value}), self.assertRaises(ValueError):
                    verify()
            verify()
            consumer = root / "consumer"
            consumer.mkdir()

            def fril(*args):
                return subprocess.check_output([CLI, *args], cwd=consumer, env={
                    "PATH": os.environ["PATH"], "HOME": work, "XDG_CONFIG_HOME": str(root / "config"),
                })

            fril("registry", "add", "frilassets", str(asset / "registry.json"))
            fril("registry", "add", "frilcraft", str(root / "registry.json"))
            fril("add", "frilcraft/component", "--json")
            self.assertEqual((consumer / "model.bin").read_bytes(), binary)
            self.assertEqual((consumer / "component.txt").read_text(), "fixture component")

    def test_update_evidence_must_match_current_and_candidate_pins(self):
        before, candidate = proposal.candidate_entry(proposal.read_json(DIRECTORY), REQUEST, "FrilLab/frilcraft")
        after = {**ENTRY, **candidate}
        report = {
            "request": REQUEST, "before": before, "candidate": candidate,
            "manifest": {"path": REQUEST["manifest_path"], "sha256": REQUEST["manifest_sha256"]},
            "license": {"path": REQUEST["license_path"]},
            "friladd": {"version": proposal.FRILADD, "manifestSha256": REQUEST["manifest_sha256"]},
        }
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            with self.assertRaisesRegex(ValueError, "Missing or unsafe"):
                review.check_transition(ENTRY, after, root)
            path = root / review.evidence_path(ENTRY["id"])
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(report))
            review.check_transition(ENTRY, after, root)
            with self.assertRaisesRegex(ValueError, "stale"):
                review.check_transition({**ENTRY, "manifestSha256": "a" * 64}, after, root)
            with self.assertRaisesRegex(ValueError, "Change status"):
                review.check_transition(ENTRY, {**after, "status": "suspended"}, root)
            report["manifest"]["sha256"] = "a" * 64
            path.write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, "differs"):
                review.check_transition(ENTRY, after, root)

    def test_approval_must_match_pr_maintainer_and_pin(self):
        after = {**ENTRY, "status": "suspended"}
        url = f"https://github.com/{proposal.REPO}/pull/10#issuecomment-20"
        timestamp = "2026-11-29T08:08:39Z"
        after["review"] = {"reviewer": "maintainer", "reviewedAt": timestamp,
                           "notes": f"Approval: {url} | Scope: suspend | Limitations: incident only"}
        comment = {
            "issue_url": f"https://{proposal.API}/repos/{proposal.REPO}/issues/10", "html_url": url,
            "user": {"login": "maintainer"}, "author_association": "MEMBER",
            "created_at": timestamp, "updated_at": timestamp,
            "body": "```json\n" + json.dumps(review.approval_document(ENTRY, after, "suspend", "incident only")) + "\n```",
        }
        review.check_approval(ENTRY, after, {"number": 10}, {"maintainer"}, lambda _: comment)
        for key, value in (("user", {"login": "stranger"}), ("body", "approval of another pin"),
                           ("updated_at", "2026-11-29T09:00:00Z"), ("issue_url", "another PR")):
            with self.subTest(key=key), patch.dict(comment, {key: value}), self.assertRaises(ValueError):
                review.check_approval(ENTRY, after, {"number": 10}, {"maintainer"}, lambda _: comment)

    def test_draft_creation_and_retry_keep_catalog_unchanged(self):
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            remote, checkout = work / "remote", work / "checkout"
            real_git = proposal.git
            real_git("init", "--bare", "--initial-branch=main", str(remote))
            real_git("init", "--initial-branch=main", str(checkout))
            os.chdir(checkout)
            try:
                Path("registries.json").write_bytes(DIRECTORY)
                real_git("add", "registries.json")
                real_git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "main")
                real_git("push", str(remote), "HEAD:main")

                def local_git(*args):
                    return real_git(*(str(remote) if arg.startswith("https://github.com/") else arg for arg in args))

                prs = []

                def fake_gh(*args):
                    if args[0] == "api":
                        return json.dumps(prs)
                    self.assertEqual(args[:2], ("pr", "create"))
                    self.assertIn("--draft", args)
                    prs.append({"base": {"ref": "main"}, "html_url": "https://example.test/pull/1"})
                    return prs[0]["html_url"]

                for request, directory in (
                    (REQUEST, proposal.read_json(DIRECTORY)),
                    ({**REQUEST, "operation": "register", "provider_id": "frilassets"}, proposal.read_json(DIRECTORY)),
                ):
                    repo = f"FrilLab/{request['provider_id']}"
                    before, candidate = proposal.candidate_entry(directory, request, repo)
                    report = work / "evidence.json"
                    report.write_text(json.dumps({"request": request, "before": before, "candidate": candidate}))
                    prs.clear()
                    with patch.object(draft, "git", local_git), patch.object(draft, "gh", fake_gh):
                        draft.open_pr(report)
                        draft.open_pr(report)
                        self.assertEqual(len(prs), 1)
                        prs.clear()
                        draft.open_pr(report)  # Resume after push succeeded but PR creation failed.
                        report.write_text(report.read_text() + "\n")
                        with self.assertRaises(ValueError):
                            draft.open_pr(report)
                    self.assertEqual(real_git("show", "HEAD:registries.json"), DIRECTORY)
            finally:
                os.chdir(ROOT)


if __name__ == "__main__":
    unittest.main()
