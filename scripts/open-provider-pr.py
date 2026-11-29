#!/usr/bin/env python3
"""Publish verified evidence as a draft PR without changing the catalog."""

import json
import subprocess
import sys
from importlib import import_module
from pathlib import Path

proposal = import_module("provider-proposal")
review = import_module("provider-review")
require = proposal.require
git = proposal.git


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def open_pr(report_file):
    raw = report_file.read_bytes()
    report = proposal.read_json(raw)
    request = report["request"]
    proposal.check_request(request)
    provider = request["provider_id"]
    branch = f"provider-proposals/{provider}"
    path = review.evidence_path(provider)
    ref = f"refs/heads/{branch}"
    remote = f"https://github.com/{proposal.REPO}.git"
    git("fetch", "--no-tags", remote, "refs/heads/main")
    main = git("rev-parse", "FETCH_HEAD").decode().strip()
    directory = proposal.read_json(git("show", f"{main}:registries.json"))
    repository = report["candidate"]["repository"].removeprefix("https://github.com/")
    before, candidate = proposal.candidate_entry(directory, request, repository)
    require(report["before"] == before and report["candidate"] == candidate,
            "Directory changed since verification; verify again against main")
    prs = json.loads(gh("api", "--method", "GET", f"repos/{proposal.REPO}/pulls",
                        "-f", "state=open", "-f", f"head=FrilLab:{branch}"))
    require(len(prs) <= 1 and all(pr["base"]["ref"] == "main" for pr in prs),
            "Unexpected PR uses the proposal branch")
    if git("ls-remote", "--heads", remote, ref).strip():
        git("fetch", "--no-tags", remote, ref)
        require(git("show", f"FETCH_HEAD:{path}") == raw,
                "Proposal branch already contains different evidence; resolve it manually")
        if prs:
            print(prs[0]["html_url"])
            return
        require(git("diff", "--name-status", "FETCH_HEAD^", "FETCH_HEAD").decode().strip()
                in (f"M\t{path}", f"A\t{path}"), "Orphaned branch includes changes beyond the proposal")
        require(git("rev-parse", "FETCH_HEAD^").decode().strip() == main,
                "Orphaned proposal branch is stale; remove it and retry")
    else:
        require(not prs, "An open PR already uses the proposal branch")
        require(not git("status", "--porcelain", "--untracked-files=no").strip(),
                "Use a clean checkout to open a provider PR")
        git("switch", "--detach", main)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        git("add", "--", str(path))
        git("-c", "user.name=FrilRegistry Automation", "-c", "user.email=actions@users.noreply.github.com",
            "commit", "-m", f"Propose {provider} {request['operation']}", "--", str(path))
        git("-c", "credential.https://github.com.helper=",
            "-c", "credential.https://github.com.helper=!gh auth git-credential",
            "push", f"--force-with-lease={ref}:", remote, f"HEAD:{ref}")
    print(gh("pr", "create", "--repo", proposal.REPO, "--base", "main",
             "--head", branch, "--draft", "--title", f"Propose {provider} {request['operation']}",
             "--body", f"Submission #{request['issue_number']}. See the verified candidate and blob evidence in `{path}`.\n\n"
             "The catalog diff is intentionally empty. A maintainer must inspect the pinned source, license and "
             "provenance, record an explicit decision on this PR, apply the reviewed catalog change, and wait for "
             "required validation before merging. See CONTRIBUTING.md."))


if __name__ == "__main__":
    try:
        open_pr(Path(sys.argv[1]))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"Draft PR generation failed: {error}")
