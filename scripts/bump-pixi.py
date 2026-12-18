#!/usr/bin/env python3
"""Bump the pixi version that every modelconda workflow pins.

Usage: python scripts/bump-pixi.py v0.88.0 [--dry-run]

Rewrites each `pixi-version:` line in `.github/workflows/` and opens one pull request per
repository, so each repository's CI tries the new pixi before it merges. Steps without a
`pixi-version:` line are left alone. Needs `gh` logged in with write access to the repositories.
"""

import argparse
import base64
import json
import re
import subprocess
import sys

ORG = "modelconda"
PIN = re.compile(r"""(pixi-version:\s*["']?)(v\d+\.\d+\.\d+)""")


def gh(*args, payload=None, check=True):
    result = subprocess.run(
        ["gh", *args, *(["--input", "-"] if payload is not None else [])],
        input=json.dumps(payload) if payload is not None else None,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        if not check:
            return None
        sys.exit(f"gh {' '.join(args)}: {result.stderr.strip() or result.stdout.strip()}")
    return json.loads(result.stdout) if result.stdout.strip() else None


def workflow_changes(repo, ref, version):
    listing = gh("api", f"repos/{ORG}/{repo}/contents/.github/workflows?ref={ref}", check=False)
    changes, old = {}, set()
    for entry in listing or []:
        if entry["type"] != "file" or not entry["name"].endswith((".yml", ".yaml")):
            continue
        blob = gh("api", f"repos/{ORG}/{repo}/contents/{entry['path']}?ref={ref}")
        text = base64.b64decode(blob["content"]).decode()
        old.update(match.group(2) for match in PIN.finditer(text))
        new = PIN.sub(lambda m: m.group(1) + version, text)
        if new != text:
            changes[entry["path"]] = new
    return changes, old - {version}


def open_pull_request(repo, base, head, changes, old, version, branch):
    tree = [
        {
            "path": path,
            "mode": "100644",
            "type": "blob",
            "sha": gh(
                "api",
                f"repos/{ORG}/{repo}/git/blobs",
                payload={"content": base64.b64encode(text.encode()).decode(), "encoding": "base64"},
            )["sha"],
        }
        for path, text in changes.items()
    ]
    base_tree = gh("api", f"repos/{ORG}/{repo}/git/commits/{head}")["tree"]["sha"]
    tree_sha = gh("api", f"repos/{ORG}/{repo}/git/trees", payload={"base_tree": base_tree, "tree": tree})["sha"]
    title = f"Bump pixi to {version}"
    body = (
        f"Updates `pixi-version` from {', '.join(sorted(old))} to {version} in "
        f"{', '.join(f'`{p}`' for p in sorted(changes))}.\n\n"
        f"Release notes: https://github.com/prefix-dev/pixi/releases/tag/{version}\n"
    )
    commit = gh(
        "api",
        f"repos/{ORG}/{repo}/git/commits",
        payload={"message": f"{title}\n\n{body}", "tree": tree_sha, "parents": [head]},
    )
    gh("api", f"repos/{ORG}/{repo}/git/refs", payload={"ref": f"refs/heads/{branch}", "sha": commit["sha"]})
    pr = gh(
        "api",
        f"repos/{ORG}/{repo}/pulls",
        payload={"title": title, "body": body, "head": branch, "base": base},
    )
    return pr["html_url"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("version", help="pixi release tag, for example v0.88.0")
    parser.add_argument("--dry-run", action="store_true", help="list the changes without opening pull requests")
    args = parser.parse_args()
    version = args.version
    if not re.fullmatch(r"v\d+\.\d+\.\d+", version):
        sys.exit("The version must look like v0.88.0, the form setup-pixi accepts.")
    if gh("api", f"repos/prefix-dev/pixi/releases/tags/{version}", check=False) is None:
        sys.exit(f"prefix-dev/pixi has no release {version}.")

    branch = f"bump-pixi-{version}"
    repos = gh("repo", "list", ORG, "--no-archived", "--limit", "200", "--json", "name,defaultBranchRef")
    for repo in sorted(repos, key=lambda r: r["name"]):
        name, base = repo["name"], (repo["defaultBranchRef"] or {}).get("name")
        if not base:
            continue
        head = gh("api", f"repos/{ORG}/{name}/commits/{base}")["sha"]
        changes, old = workflow_changes(name, head, version)
        if not changes:
            print(f"{name}: nothing to change")
        elif args.dry_run:
            print(f"{name}: {', '.join(sorted(old))} -> {version} in {', '.join(sorted(changes))}")
        elif gh("api", f"repos/{ORG}/{name}/branches/{branch}", check=False) is not None:
            print(f"{name}: branch {branch} already exists, skipped")
        else:
            print(f"{name}: {open_pull_request(name, base, head, changes, old, version, branch)}")


if __name__ == "__main__":
    main()
