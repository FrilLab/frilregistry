#!/usr/bin/env python3
"""Check the human decision for a catalog change on its protected-main PR."""

import json
import os
import re
import sys
from importlib import import_module
from pathlib import Path

proposal = import_module("provider-proposal")
require = proposal.require
pin = proposal.pin
read_json = proposal.read_json


def approval_document(before, after, scope, limitations):
    return {"decision": "approve", "before": pin(before), "after": pin(after), "scope": scope, "limitations": limitations}


def evidence_path(provider):
    require(proposal.valid_id(provider), "Only official proposals are accepted")
    return Path("admissions", "proposals", f"{provider}.json")


def check_transition(before, after, root):
    require(after and after["tier"] == "official", "Preserve directory history and keep community admission closed")
    if before:
        require(before["tier"] == after["tier"]
                and before["repository"].lower() == after["repository"].lower(),
                "An update must preserve provider identity")
    snapshot_keys = ("registryUrl", "reviewedRevision", "manifestSha256")
    if before and all(before[k] == after[k] for k in snapshot_keys):
        return
    if before:
        require(after["status"] == before["status"], "Change status in a separate reviewed PR")
    report_path = root / evidence_path(after["id"])
    require(report_path.is_file() and report_path.absolute() == report_path.resolve()
            and report_path.stat().st_size <= 8 * proposal.MIB, "Missing or unsafe provider verification report")
    report = read_json(report_path.read_bytes())
    request = report["request"]
    proposal.check_request(request)
    require(request["provider_id"] == after["id"], "Proposal ID differs from the catalog entry")
    previous = {"registries": [before] if before else []}
    repository = after["repository"].removeprefix("https://github.com/")
    expected_before, expected_candidate = proposal.candidate_entry(previous, request, repository)
    require(report["before"] == expected_before and report["candidate"] == expected_candidate,
            "Verification report is stale or names another snapshot")
    require(all(expected_candidate[k] == pin(after)[k] for k in expected_candidate if k != "status")
            and report["manifest"]["path"] == request["manifest_path"]
            and report["manifest"]["sha256"] == after["manifestSha256"]
            and report["license"]["path"] == request["license_path"]
            and report["friladd"]["version"] == proposal.FRILADD
            and report["friladd"]["manifestSha256"] == after["manifestSha256"],
            "Verification report differs from the proposed snapshot")


def check_approval(before, after, event, maintainers, get_comment):
    review = after["review"]
    pr = event["number"]
    prefix = f"https://github.com/{proposal.REPO}/pull/{pr}#issuecomment-"
    match = re.fullmatch(rf"Approval: {re.escape(prefix)}([1-9][0-9]{{0,19}}) \| Scope: (.+) \| Limitations: (.+)",
                         review["notes"])
    require(match, "Record approval, scope and limitations in the directory review notes")
    comment_id, scope, limitations = match.groups()
    comment = get_comment(comment_id)
    require(comment["issue_url"] == f"https://{proposal.API}/repos/{proposal.REPO}/issues/{pr}"
            and comment["html_url"] == prefix + comment_id, "Approval must be on this PR")
    require(comment["user"]["login"] == review["reviewer"]
            and review["reviewer"].lower() in maintainers
            and comment["author_association"] in ("MEMBER", "OWNER", "COLLABORATOR"),
            "Approval must come from an authorized FrilLab maintainer")
    require(review["reviewedAt"] == comment["created_at"] == comment["updated_at"],
            "Record the UTC time of an unedited approval comment")
    start, end = "```json\n", "\n```"
    body = comment["body"].replace("\r\n", "\n").strip()
    require(body.startswith(start) and body.endswith(end)
            and read_json(body[len(start):-len(end)].encode()) == approval_document(before, after, scope, limitations),
            "Approval comment must match the exact change, scope and limitations")


def validate(base, root, event):
    maintainers = proposal.maintainers((base / ".github/CODEOWNERS").read_text())
    require(event["repository"]["full_name"] == proposal.REPO and event["pull_request"]["base"]["ref"] == "main",
            "Approval must be recorded on a PR to protected main")
    old, new = ({entry["id"]: entry for entry in read_json((path / "registries.json").read_bytes())["registries"]}
                for path in (base, root))
    for provider in sorted(old.keys() | new.keys()):
        before, after = old.get(provider), new.get(provider)
        if before == after:
            continue
        check_transition(before, after, root)
        check_approval(before, after, event, maintainers, lambda comment_id: proposal.api(
            f"/repos/{proposal.REPO}/issues/comments/{comment_id}", os.getenv("GH_TOKEN")
        ))


if __name__ == "__main__":
    try:
        validate(Path(sys.argv[1]), Path(sys.argv[2]), read_json(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes()))
        print("Catalog changes match recorded maintainer approval.")
    except (ValueError, KeyError, TypeError, OSError) as error:
        sys.exit(f"Provider approval check failed: {str(error)[:500]!r}")
