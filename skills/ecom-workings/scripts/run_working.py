"""Start, watch and inspect the e-commerce workings that run as GitHub Actions workflows.

The workings (report bots) live in the GitHub repository bindalbhikan/ravan-workings
and run there; this script only drives them through the
GitHub CLI (`gh`), which must be logged in.

    python run_working.py inputs  <workflow>                 the inputs a workflow takes
    python run_working.py start   <workflow> [key=value ...]  start a run (prints its id and url)
    python run_working.py start   <workflow> --wait [...]     start and wait for the result
    python run_working.py status  <workflow> [--limit N]      the latest runs of a workflow
    python run_working.py watch   <run id>                    wait for a run to finish

A workflow is named by its file, e.g. sale.yml. Exit code 0 = success, 1 = the run failed,
2 = bad usage or gh error.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

REPO = "bindalbhikan/ravan-workings"     # RAVAN's own workings; never Ultron's repo


def gh(*args: str, check: bool = True) -> str:
    done = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and done.returncode:
        sys.stderr.write(done.stderr or done.stdout)
        raise SystemExit(2)
    return done.stdout


def inputs(workflow: str) -> int:
    import re
    text = gh("workflow", "view", workflow, "-R", REPO, "--yaml")
    block = text.split("workflow_dispatch:", 1)[-1].split("\nconcurrency:", 1)[0].split("\njobs:", 1)[0]
    found = re.findall(r"^      (\w+):\s*\n\s+description:\s*\"?(.*?)\"?\s*$", block, re.M)
    if not found:
        print(f"{workflow}: no inputs")
    for name, about in found:
        print(f"{name}: {about}")
    return 0


def latest(workflow: str, limit: int) -> list[dict]:
    out = gh("run", "list", "--workflow", workflow, "-R", REPO, "--limit", str(limit),
             "--json", "databaseId,status,conclusion,createdAt,event,url")
    return json.loads(out or "[]")


def status(workflow: str, limit: int) -> int:
    for run in latest(workflow, limit):
        print(f"{run['databaseId']}  {run['createdAt']}  {run['status']:<11} {run['conclusion'] or '-':<10} {run['url']}")
    return 0


def watch(run_id: str) -> int:
    subprocess.run(["gh", "run", "watch", run_id, "-R", REPO, "--interval", "20"], capture_output=True)
    run = json.loads(gh("run", "view", run_id, "-R", REPO, "--json", "status,conclusion,url"))
    print(f"run {run_id}: {run['status']} / {run['conclusion']}  {run['url']}")
    return 0 if run["conclusion"] == "success" else 1


def start(workflow: str, pairs: list[str], wait: bool) -> int:
    fields = []
    for pair in pairs:
        if "=" not in pair:
            sys.stderr.write(f"input {pair!r} is not key=value\n")
            return 2
        fields += ["-f", pair]
    since = datetime.now(timezone.utc)
    gh("workflow", "run", workflow, "-R", REPO, *fields)
    for _ in range(20):                       # the new run shows up after a few seconds
        time.sleep(3)
        for run in latest(workflow, 5):
            created = datetime.fromisoformat(run["createdAt"].replace("Z", "+00:00"))
            if run["event"] == "workflow_dispatch" and created >= since.replace(microsecond=0):
                print(f"started run {run['databaseId']}  {run['url']}")
                return watch(str(run["databaseId"])) if wait else 0
    print("started; the run id did not show up yet, check: status " + workflow)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("inputs", "start", "status", "watch"):
        print(__doc__)
        return 2
    cmd, target, rest = argv[0], argv[1], argv[2:]
    if cmd == "inputs":
        return inputs(target)
    if cmd == "status":
        limit = int(rest[rest.index("--limit") + 1]) if "--limit" in rest else 5
        return status(target, limit)
    if cmd == "watch":
        return watch(target)
    wait = "--wait" in rest
    return start(target, [r for r in rest if r != "--wait"], wait)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
