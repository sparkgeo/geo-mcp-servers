#!/usr/bin/env python3
"""Scan upstream source that changed since the approved snapshot. Advisory.

    python scripts/scan_upstream.py scan TARGETS_JSON
    python scripts/scan_upstream.py merge LINES_MD BODY_MD

Run by verify.yml. `scan` runs in the upstream-scan job: TARGETS_JSON lists
catalog repos whose default branch moved since servers.lock.json ({name,
full_name, sha}). For each, fetch that exact commit and run:

  skill-scanner scan-all --recursive   offline; covers repos that ship agent
                                       skills (most MCP servers have none, and
                                       report "No skills found")
  mcp-scanner behavioral               only when MCP_SCANNER_LLM_API_KEY is
                                       set: it sends source to an LLM

Repos with findings become "Re-check" lines in the `lines` step output.
`merge` runs in the report job and puts them at the top of BODY_MD, the drift
issue body. The issue is public and the repo lists servers without assessing
them, so these lines only point a maintainer at an entry; they give no verdict.
Scanner output is written only to the job summary, never to the issue: it
quotes upstream code, which is attacker-controlled text.

Nothing from an upstream repo is executed. Clones skip hooks, LFS smudge and
submodules, and the scanners read files without running them.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

# shortcut: caps LLM cost per run; the rest wait for the next refresh. A full
# rescan raises it through SCAN_MAX_REPOS.
MAX_REPOS = int(os.environ.get("SCAN_MAX_REPOS", "10"))
TIMEOUT = 600
FULL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}")
SHA = re.compile(r"[0-9a-f]{40}")
UNSAFE = re.compile(r"Unsafe items:\s*(\d+)")
SEVERE = re.compile(r"^\s*(Critical|High):\s*(\d+)\s*$", re.M)
NO_SKILLS = "No skills found to scan"
NO_MATCH = "No results match the specified filters"
LLM_FAILED = "alignment check failed"  # mcp-scanner's log line when one LLM check fails


def valid(t: dict) -> bool:
    """full_name and sha go into a git URL and command line: accept only their exact shapes."""
    return bool(FULL_NAME.fullmatch(t.get("full_name", "")) and SHA.fullmatch(t.get("sha", ""))
                and ".." not in t["full_name"])


def fetch(t: dict, dest: Path) -> None:
    git = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", "-C", str(dest)]
    dest.mkdir(parents=True)
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["fetch", "-q", "--depth", "1", "--no-recurse-submodules",
                          f"https://github.com/{t['full_name']}.git", t["sha"]],
                   check=True, timeout=TIMEOUT)
    subprocess.run(git + ["checkout", "-q", "FETCH_HEAD"], check=True)


def run(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return -1, f"timed out after {TIMEOUT}s"


def skill_hits(out: str) -> int | None:
    """Critical + high findings in a scan-all summary; 0 if no skills; None if unreadable.

    skill-scanner exits 1 for findings, for "no skills", and for errors alike,
    so the summary text is the only reliable signal.
    """
    if NO_SKILLS in out:
        return 0
    counts = SEVERE.findall(out)
    return sum(int(n) for _, n in counts) if counts else None


def mcp_hits(out: str) -> tuple[int | None, int]:
    """(high-severity unsafe tools, failed LLM checks) from mcp-scanner's summary.

    With --severity-filter high, a clean scan prints NO_MATCH and no
    "Unsafe items" line. A failed LLM check drops its tool from the summary
    entirely, so a run where every check failed also looks clean: the
    failure count comes from the log lines instead. None if the summary is
    missing (crash, timeout).
    """
    failed = out.count(LLM_FAILED)
    m = UNSAFE.search(out)
    if m:
        return int(m.group(1)), failed
    return (0 if NO_MATCH in out else None), failed


def scan(t: dict, src: Path) -> list[str]:
    """Return the scanners that flagged this commit. Scanner errors only warn:
    they say nothing about the upstream code."""
    flagged = []
    _, out = run(["skill-scanner", "scan-all", str(src), "--recursive", "--format", "summary"])
    report(t, "skill-scanner", out)
    hits = skill_hits(out)
    if hits is None:
        print(f"::warning::{t['full_name']}: skill-scanner gave no readable result")
    elif hits:
        flagged.append(f"skill-scanner: {hits}")

    if os.environ.get("MCP_SCANNER_LLM_API_KEY"):
        rc, out = run(["mcp-scanner", "--severity-filter", "high", "--format", "summary",
                       "behavioral", str(src)])
        report(t, "mcp-scanner behavioral", out)
        unsafe, failed = mcp_hits(out)
        if unsafe is None or rc != 0:
            print(f"::warning::{t['full_name']}: mcp-scanner gave no readable result (exit {rc})")
        else:
            if failed:
                print(f"::warning::{t['full_name']}: {failed} mcp-scanner LLM check(s) failed; "
                      f"the result covers only the checks that ran")
            if unsafe:
                flagged.append(f"mcp-scanner: {unsafe}")
    return flagged


def report(t: dict, scanner: str, out: str) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        print(f"--- {t['full_name']} {scanner}\n{out}")
        return
    fence = out.replace("`", "'")[-20000:]  # no backticks, so the text cannot close the fence
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(f"### {t['full_name']} @ {t['sha'][:12]}: {scanner}\n\n```\n{fence}\n```\n\n")


def add_to_body(body_path: Path, lines: list[str]) -> None:
    body = body_path.read_text(encoding="utf-8") if body_path.exists() else "No changes.\n"
    if body.startswith("No changes."):
        body = body[len("No changes."):].lstrip("\n")
        body = "\n" + body
    body_path.write_text("\n".join(lines) + "\n" + body, encoding="utf-8")


def scan_all(targets_path: str) -> int:
    targets = json.loads(Path(targets_path).read_text())
    if len(targets) > MAX_REPOS:
        print(f"::notice::{len(targets)} upstream repos changed; scanning the first {MAX_REPOS}")
    lines = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(targets[:MAX_REPOS]):
            if not valid(t):
                print(f"::warning::skipping malformed target {t!r}")
                continue
            print(f"[{i + 1}/{min(len(targets), MAX_REPOS)}] {t['full_name']} @ {t['sha'][:12]}", flush=True)
            src = Path(tmp) / str(i)
            try:
                fetch(t, src)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                print(f"::warning::{t['full_name']}: fetch failed: {exc}")
                continue
            hits = scan(t, src)
            if hits:
                lines.append(f"- **Re-check** — {t['name']}: the upstream scan reported findings "
                             f"at commit `{t['sha'][:12]}` ({', '.join(hits)}). Not a verdict "
                             f"on the server; details in the run's job summary.")
    eof = f"EOF_{uuid.uuid4().hex}"
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as fh:
        fh.write(f"flagged={len(lines)}\n")
        fh.write(f"lines<<{eof}\n" + "".join(f"{x}\n" for x in lines) + f"{eof}\n")
    print(f"{len(lines)} upstream repo(s) flagged")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["scan"] and len(argv) == 2:
        return scan_all(argv[1])
    if argv[:1] == ["merge"] and len(argv) == 3:
        lines = [x for x in Path(argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
        if lines:
            add_to_body(Path(argv[2]), lines)
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
