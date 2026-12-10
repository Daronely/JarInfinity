#!/usr/bin/env python3
"""JarInfinity heartbeat bot.

Every run drops one commit into the jar: appends a line to activity.log,
bumps stats.json and commits via the GitHub REST API.

The token comes from GH_TOKEN / GITHUB_TOKEN (on GitHub Actions this is the
built-in ephemeral token). No PAT is ever stored in this repo.

Local run:  GH_TOKEN=<PAT with repo scope> python3 bot.py
"""
import base64
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com"
REPO = os.environ.get("JAR_REPO", "daronely/JarInfinity")
BRANCH = os.environ.get("JAR_BRANCH", "main")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

MUTTER = [
    "the jar echoes",
    "another drop for the jar",
    "still not empty",
    "infinite, so far",
    "the jar hums along",
    "a tiny splash",
    "kept warm at 5-minute intervals",
    "collecting moments",
    "the jar remembers",
    "quiet and steady",
    "filling up, slowly forever",
    "this commit is basically a heartbeat",
    "the graph gets one more green square",
    "tick, tock, commit",
    "a pebble of progress",
    "the jar turns, and turns",
    "jar status: infinite",
    "somewhere a runner smiles",
]


def api(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        f"{API}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"token {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "jarinfinity-bot",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise SystemExit(f"[jar] {method} {path} -> HTTP {e.code}\n{detail}")


def head_state():
    ref = api("GET", f"/repos/{REPO}/git/ref/heads/{BRANCH}")
    head = ref["object"]["sha"]
    commit = api("GET", f"/repos/{REPO}/git/commits/{head}")
    tree_sha = commit["tree"]["sha"]
    tree = api("GET", f"/repos/{REPO}/git/trees/{tree_sha}?recursive=1")
    entries = {e["path"]: e["sha"] for e in tree.get("tree", []) if e["type"] == "blob"}
    return head, tree_sha, entries


def blob_text(sha):
    b = api("GET", f"/repos/{REPO}/git/blobs/{sha}")
    if b.get("encoding") == "base64":
        return base64.b64decode(b["content"]).decode(errors="replace")
    return b.get("content", "")


def put_blob(text):
    return api("POST", f"/repos/{REPO}/git/blobs", {"content": text, "encoding": "utf-8"})["sha"]


def main():
    if not TOKEN:
        raise SystemExit("[jar] no token — set GH_TOKEN or GITHUB_TOKEN")
    head, tree_sha, entries = head_state()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    stats = {}
    if "stats.json" in entries:
        try:
            stats = json.loads(blob_text(entries["stats.json"]) or "{}")
        except ValueError:
            stats = {}
    n = int(stats.get("total_heartbeats", 0)) + 1
    note = MUTTER[(n - 1) % len(MUTTER)]

    old_log = blob_text(entries["activity.log"]) if "activity.log" in entries else ""
    new_log = old_log + f"[{now}] heartbeat #{n} — {note}\n"

    stats.update(total_heartbeats=n, last_heartbeat=now, updated_at=now)
    stats_text = json.dumps(stats, indent=2, sort_keys=True) + "\n"

    new_tree = api(
        "POST",
        f"/repos/{REPO}/git/trees",
        {
            "base_tree": tree_sha,
            "tree": [
                {"path": "activity.log", "mode": "100644", "type": "blob", "sha": put_blob(new_log)},
                {"path": "stats.json", "mode": "100644", "type": "blob", "sha": put_blob(stats_text)},
            ],
        },
    )["sha"]

    commit = api(
        "POST",
        f"/repos/{REPO}/git/commits",
        {"message": f"heartbeat #{n} @ {now}", "tree": new_tree, "parents": [head]},
    )
    try:
        api("PATCH", f"/repos/{REPO}/git/refs/heads/{BRANCH}", {"sha": commit["sha"]})
    except SystemExit as e:
        print(f"[jar] heartbeat #{n} skipped — branch moved while we worked:\n{e}")
        return
    print(f"[jar] heartbeat #{n} committed {commit['sha'][:8]} — {note}")


if __name__ == "__main__":
    main()
