#!/usr/bin/env python3
"""Self-check for scan_upstream.py: python scripts/test_scan_upstream.py

Plain asserts, no network. Run in CI by verify.yml (self-scan job).
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_upstream as s  # noqa: E402

SHA = "a" * 40

# Only exact owner/repo and 40-hex SHAs reach git.
assert s.valid({"full_name": "owner/repo.name_x-1", "sha": SHA})
for bad in ({"full_name": "owner/repo", "sha": "HEAD"},
            {"full_name": "owner/repo", "sha": SHA[:39]},
            {"full_name": "../etc/passwd", "sha": SHA},
            {"full_name": "owner/..", "sha": SHA},
            {"full_name": "owner/repo --upload-pack=x", "sha": SHA},
            {"full_name": "-owner/repo", "sha": SHA},
            {"full_name": "owner/repo", "sha": SHA + "\n"},
            {}):
    assert not s.valid(bad), bad

# Flagged lines go on top of the drift body, replacing a bare "No changes."
with tempfile.TemporaryDirectory() as d:
    body = Path(d) / "b.md"
    body.write_text("No changes.\n\nFooter text.\n")
    s.add_to_body(body, ["- **HIGH** — x: flagged"])
    text = body.read_text()
    assert text.startswith("- **HIGH** — x: flagged\n"), text
    assert "No changes." not in text and "Footer text." in text, text

    body.write_text("- **HIGH** — y: moved\n\nFooter text.\n")
    s.add_to_body(body, ["- **HIGH** — x: flagged"])
    assert body.read_text().splitlines()[:2] == ["- **HIGH** — x: flagged", "- **HIGH** — y: moved"]

    # merge: the report job's entry point. Blank input (no scan, or nothing
    # flagged) leaves the drift body untouched.
    lines = Path(d) / "l.md"
    body.write_text("No changes.\n\nFooter text.\n")
    lines.write_text("\n")
    assert s.main(["merge", str(lines), str(body)]) == 0
    assert body.read_text() == "No changes.\n\nFooter text.\n"
    lines.write_text("- **HIGH** — x: flagged\n")
    assert s.main(["merge", str(lines), str(body)]) == 0
    assert body.read_text().startswith("- **HIGH** — x: flagged\n"), body.read_text()

# skill-scanner summaries: exit codes are useless, so the text decides.
assert s.skill_hits("No skills found to scan.\n") == 0
assert s.skill_hits("Findings by Severity:\n  Critical: 0\n     High: 0\n   Medium: 3\n") == 0
assert s.skill_hits("Findings by Severity:\n  Critical: 1\n     High: 2\n") == 3
assert s.skill_hits("Traceback (most recent call last): boom") is None

# mcp-scanner summaries (--severity-filter high): clean, flagged, failed, crashed.
CLEAN = "=== MCP Scanner Results Summary ===\nTotal tools scanned: 7\nNo results match the specified filters.\n"
assert s.mcp_hits(CLEAN) == (0, 0)
assert s.mcp_hits("Items matching filters: 2\nSafe items: 0\nUnsafe items: 2\n") == (2, 0)
FAILED = "x - ERROR - alignment check failed function=a\n" * 3 + CLEAN.replace("7", "0")
assert s.mcp_hits(FAILED) == (0, 3)
assert s.mcp_hits("Traceback (most recent call last): boom") == (None, 0)

# Verdicts: a flag wins; otherwise clean only if every scanner gave a result.
assert s.verdict(["mcp-scanner: 1 high"], False) == "flagged"
assert s.verdict([], True) == "clean"
assert s.verdict([], False) == "incomplete"

# record: a result lands on its entry only while the entry is at the scanned
# commit; a stale or malformed result is dropped, and other entries keep theirs.
OTHER = "b" * 40
lock = {"entries": {
    "u1": {"state": {"head_sha": SHA}},
    "u2": {"state": {"head_sha": OTHER}},
    "u3": {"state": {"head_sha": SHA}, "scan": {"sha": SHA, "result": "clean", "scanned": "2026-01-01"}},
}}
s.record([{"key": "u1", "sha": SHA, "result": "clean", "scanned": "2026-12-06"},
          {"key": "u2", "sha": SHA, "result": "clean", "scanned": "2026-12-06"},
          {"key": "u3", "sha": SHA, "result": "<b>", "scanned": "2026-12-06"},
          {"key": "nope", "sha": SHA, "result": "clean", "scanned": "2026-12-06"}], lock)
e = lock["entries"]
assert e["u1"]["scan"] == {"sha": SHA, "result": "clean", "scanned": "2026-12-06"}, e["u1"]
assert "scan" not in e["u2"] and e["u3"]["scan"]["scanned"] == "2026-01-01", e
with tempfile.TemporaryDirectory() as d:
    lp, rp = Path(d) / "lock.json", Path(d) / "r.json"
    lp.write_text(json.dumps({"entries": {"u1": {"state": {"head_sha": SHA}}}}))
    rp.write_text("\n")  # scan job skipped: empty output
    assert s.main(["record", str(rp), str(lp)]) == 0
    assert "scan" not in json.loads(lp.read_text())["entries"]["u1"]

print("scan_upstream self-check passed")
