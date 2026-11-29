#!/usr/bin/env python3
"""Prepare verifiable provider evidence from pinned public FrilLab Git blobs."""

import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
from functools import lru_cache
from importlib import import_module
from pathlib import Path, PurePosixPath

unique_object = import_module("check-json-duplicates").unique_object
REPO = "FrilLab/frilregistry"
API = "api.github.com"
RAW = "raw.githubusercontent.com"
MIB = 1024 * 1024
FRILADD = "0.2.3"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object)


def git(*arguments):
    return subprocess.check_output(["git", *arguments])


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r"fril[a-z0-9-]{0,59}", value)


def valid_path(value):
    return isinstance(value, str) and len(value) <= 1500 and all(
        part not in (".", "..") and re.fullmatch(r"[A-Za-z0-9._@-]+", part)
        for part in value.split("/")
    )


def maintainers(codeowners):
    # The global CODEOWNERS rule names the individual admission maintainers.
    [global_rule] = [
        line.split()[1:] for line in codeowners.splitlines()
        if line.split()[:1] == ["*"]
    ]
    require(all(re.fullmatch(r"@[A-Za-z0-9-]+", owner) for owner in global_rule),
            "Global CODEOWNERS must list individual maintainers")
    return {owner[1:].lower() for owner in global_rule}


@lru_cache(maxsize=2)
def public_address(host):
    addresses = [item[4][0] for item in socket.getaddrinfo(host, 443, socket.AF_INET)]
    require(addresses and all(ipaddress.ip_address(addr).is_global
                              and not ipaddress.ip_address(addr).is_multicast
                              and not ipaddress.ip_address(addr).is_reserved
                              for addr in addresses), "GitHub DNS must resolve to public addresses")
    return addresses[0]


def download(host, path, limit, consume, token=None):
    require(host in (API, RAW) and path.startswith("/") and not path.startswith("//"),
            "Unexpected GitHub destination")
    connection = http.client.HTTPSConnection(host, timeout=15)
    address = public_address(host)
    # Pin the resolved public address while retaining the original hostname for TLS.
    connection._create_connection = lambda *args: socket.create_connection((address, 443), 15)
    headers = {"User-Agent": "FrilRegistry", "Accept-Encoding": "identity"}
    if token:
        require(host == API, "Credentials are restricted to the GitHub API")
        headers["Authorization"] = f"Bearer {token}"
    try:
        connection.request("GET", path, headers=headers)
        with connection.getresponse() as response:
            require(response.status == 200, f"{host} returned HTTP {response.status}")
            size = 0
            while chunk := response.read(128 * 1024):
                size += len(chunk)
                require(size <= limit, f"{host} exceeded the expected byte limit")
                consume(chunk)
        return size
    finally:
        connection.close()


def api(path, token=None):
    body = bytearray()
    download(API, path, 16 * MIB, body.extend, token)
    return read_json(bytes(body))


def check_request(request):
    require(isinstance(request, dict) and set(request) == {"operation", "provider_id", "revision", "manifest_path",
                             "manifest_sha256", "license_path", "issue_number"},
            "Unexpected or missing proposal fields")
    require(request["operation"] in ("register", "update"), "Invalid operation")
    require(valid_id(request["provider_id"]), "Official ID must use the fril namespace")
    for field, pattern in (("revision", r"[a-f0-9]{40}"), ("manifest_sha256", r"[a-f0-9]{64}"),
                           ("issue_number", r"[1-9][0-9]{0,9}")):
        require(isinstance(request[field], str) and re.fullmatch(pattern, request[field]), f"Invalid {field}")
    for field in ("manifest_path", "license_path"):
        require(valid_path(request[field]), f"Unsafe {field}")


def pin(entry):
    if entry is None:
        return None
    return {key: entry[key] for key in ("id", "repository", "registryUrl", "reviewedRevision",
                                        "manifestSha256", "status")}


def candidate_entry(directory, request, repository):
    provider = request["provider_id"]
    current = next((entry for entry in directory["registries"] if entry["id"] == provider), None)
    require((request["operation"] == "register") == (current is None),
            "Registration requires an unused ID; updates require an existing provider")
    repo_url = f"https://github.com/{repository}"
    if current:
        require(current["tier"] == "official" and current["repository"].lower() == repo_url.lower(),
                "An update must retain its official repository identity")
    else:
        require(all(entry["repository"].lower() != repo_url.lower() for entry in directory["registries"]),
                "Repository already registered")
    revision = request["revision"]
    digest = request["manifest_sha256"]
    manifest = request["manifest_path"]
    candidate = {
        "id": provider,
        "repository": repo_url,
        "registryUrl": f"https://{RAW}/{repository}/{revision}/{manifest}",
        "reviewedRevision": revision,
        "manifestSha256": digest,
        "status": current["status"] if current else "suspended",
    }
    require(candidate != pin(current), "This snapshot already matches the directory")
    return pin(current), candidate


def stage_blob(root, repository, revision, tree, path, limit):
    require(valid_path(path), "Unsafe blob path")
    blob = tree.get(path)
    require(blob and blob["type"] == "blob" and blob["mode"] in ("100644", "100755"),
            f"Expected a regular Git blob at {path}")
    size = blob["size"]
    require(type(size) is int and 0 <= size <= limit, f"Invalid blob size for {path}")
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    git_hash = hashlib.sha1(f"blob {size}\0".encode())
    digest = hashlib.sha256()
    with target.open("wb") as stream:
        def consume(chunk):
            git_hash.update(chunk)
            digest.update(chunk)
            stream.write(chunk)

        actual_size = download(RAW, f"/{repository}/{revision}/{path}", size, consume)
    require(actual_size == size and git_hash.hexdigest() == blob["sha"],
            f"Raw bytes differ from the pinned Git blob at {path}")
    return {"path": path, "gitBlob": blob["sha"], "sha256": digest.hexdigest(), "size": size}


def verify_manifest(root, request, stage, cli):
    path = request["manifest_path"]
    manifest_blob = stage(path, MIB)
    require(manifest_blob["sha256"] == request["manifest_sha256"], "Manifest SHA-256 mismatch")
    manifest = read_json((root / path).read_bytes())
    require(isinstance(manifest, dict), "Expected a manifest object")
    version = manifest["schemaVersion"]
    require(type(version) is int and version in (1, 2), "Expected Registry v1 or v2")
    require(version == 1 or manifest.get("id") == request["provider_id"],
            "Registry v2 ID differs from the directory ID")
    require(request["license_path"] != path, "Use a separate repository license file")
    license_blob = stage(request["license_path"], MIB)
    require(license_blob["size"] > 0, "Repository license is empty")
    declarations = manifest["items"]
    require(isinstance(declarations, list) and len(declarations) <= 1000, "Invalid manifest items")
    artifacts = {}
    total = 0
    for item in declarations:
        files = item["files"]
        require(isinstance(files, list) and 1 <= len(files) <= 256, "Invalid item files")
        for file in files:
            source = file["source"]
            require(valid_path(source) and all(
                re.fullmatch(r"[A-Za-z0-9._-]*[A-Za-z0-9_-]", part) for part in source.split("/")
            ), "Unsafe resource source path")
            blob_path = str(PurePosixPath(path).parent / source)
            if blob_path not in artifacts:
                blob = stage(blob_path, min(100 * MIB if version == 2 else 10 * MIB, 512 * MIB - total))
                artifacts[blob_path] = blob
                total += blob["size"]
    result = subprocess.run(
        [cli, "registry", "verify", "--registry", str(root / path), "--project", str(root), "--json"],
        env={"PATH": os.environ["PATH"], "HOME": str(root.parent), "XDG_CONFIG_HOME": str(root.parent)}, cwd=root,
        capture_output=True, check=False, timeout=120,
    )
    # CLI diagnostics can include manifest strings. Keep them out of Actions commands.
    require(result.returncode == 0, f"FrilAdd rejected the manifest: {result.stderr.decode(errors='replace')[:500]!r}")
    verification = read_json(result.stdout)["data"]
    require(verification["manifestSha256"] == manifest_blob["sha256"], "FrilAdd manifest digest differs")
    return {
        "schemaVersion": version, "manifest": manifest_blob, "license": license_blob,
        "artifacts": sorted(artifacts.values(), key=lambda blob: blob["path"]),
        "friladd": {"version": FRILADD, **verification},
        "dependencies": {
            item["id"]: item["dependencies"] for item in declarations
            if version == 2 and item.get("dependencies")
        },
        "itemLicenses": {
            item["id"]: item["license"] for item in declarations if version == 2 and item.get("license")
        },
    }


def prepare(request, output, cli):
    check_request(request)
    provider = request["provider_id"]
    directory = read_json(Path("registries.json").read_bytes())
    candidate_entry(directory, request, f"FrilLab/{provider}")
    info = api(f"/repos/FrilLab/{provider}")
    repository = info["full_name"]
    require(info["owner"]["login"] == "FrilLab" and info["owner"]["type"] == "Organization"
            and info["name"].lower() == provider and repository == f"FrilLab/{info['name']}"
            and not info["private"], "Expected a public FrilLab-owned official repository")
    before, candidate = candidate_entry(directory, request, repository)
    issue = api(f"/repos/{REPO}/issues/{request['issue_number']}")
    require("pull_request" not in issue and issue["state"] == "open", "Use an open registry submission issue")
    revision = request["revision"]
    commit = api(f"/repos/{repository}/git/commits/{revision}")
    require(commit["sha"] == revision, "GitHub did not resolve the exact commit")
    default_branch = info["default_branch"]
    require(valid_path(default_branch), "Unsupported GitHub default branch name")
    comparison = api(f"/repos/{repository}/compare/{revision}...{default_branch}?per_page=1")
    require(comparison["merge_base_commit"]["sha"] == revision,
            "Commit must be reachable from the provider's default branch")
    tree_sha = commit["tree"]["sha"]
    require(re.fullmatch(r"[a-f0-9]{40}", tree_sha), "Invalid Git tree ID")
    tree = api(f"/repos/{repository}/git/trees/{tree_sha}?recursive=1")
    require(tree["sha"] == tree_sha and not tree["truncated"], "GitHub returned an incomplete pinned tree")
    records = {entry["path"]: entry for entry in tree["tree"]}
    cli = str(Path(cli).resolve())
    require(subprocess.check_output([cli, "--version"], text=True).strip() == f"friladd {FRILADD}",
            f"Expected published friladd {FRILADD}")
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch, "snapshot")
        root.mkdir()
        def stage(path, limit):
            return stage_blob(root, repository, revision, records, path, limit)

        evidence = verify_manifest(root, request, stage, cli)
    output.write_text(json.dumps({
        "request": request, "before": before, "candidate": candidate, "tree": tree_sha,
        **evidence,
    }, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    try:
        prepare(read_json(os.environ["PROVIDER_REQUEST"].encode()), Path(sys.argv[1]), sys.argv[2])
    except (ValueError, KeyError, IndexError, TypeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"Provider verification failed: {str(error)[:600]!r}")
