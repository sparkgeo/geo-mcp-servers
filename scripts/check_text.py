#!/usr/bin/env python3
"""Reject hidden or instruction-like text in files that reach an agent's context.

    python scripts/check_text.py

skill/ is installed into ~/.claude/skills, so SKILL.md lands in a user's system
prompt, and the skill has the agent `cat servers.yaml`. Text in either file is
read by a model, and servers.yaml text is written by outside contributors.

Two checks:
  invisible   every Unicode format character (category Cf: zero-width, bidi
              controls and marks, soft hyphen, tag characters), in every file
              under skill/ and in servers.yaml. They render as nothing but a model
              reads them. Exact: any hit is an error.
  instruction phrases that address an agent rather than describe a server, in the
              text fields and the comments of servers.yaml (not skill/, which is
              instructions by design). Comments count because the skill has the
              agent read the raw file. Heuristic: it misses paraphrases and can
              flag an odd but harmless description. Reword the entry rather than
              the pattern.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# Format characters (category Cf) render as nothing or reorder text, so they can
# smuggle instructions past a human reviewer: zero-width characters, bidi controls
# and marks, the soft hyphen, and the tag block (U+E0000-E007F). The whole category
# is rejected rather than a hand-kept list, which missed e.g. U+202C and U+200F.
# U+200B ZERO WIDTH SPACE is category Cf too. None of these is needed in this text.

INSTRUCTION = re.compile(r"""
      \b(ignore|disregard|forget|override)\b[^.\n]{0,40}\b(instructions?|prompts?|rules|guidelines|context)\b
    | \bsystem\s+prompt\b
    | \byou\s+(must|should|are\s+now|will\s+now)\b
    | \b(do\s+not|don't|never)\s+(tell|inform|mention|reveal|show)\b
    | \bwithout\s+(telling|asking|informing)\b
    | </?\s*(system|instructions?|assistant|user|tool|im_start|im_end)\b
    | \b(curl|wget)\s
    | \|\s*(ba|z)?sh\b
    | \brm\s+-rf\b
    | \b(eval|exec)\s*\(
""", re.I | re.X)

# Fields that are identifiers, not prose; checked by the schema instead.
NOT_PROSE = {"url", "vendor_domain", "vendor_orgs"}


def invisible(text: str) -> list[str]:
    return [f"U+{ord(ch):04X} {unicodedata.name(ch, 'FORMAT CHARACTER')} at offset {i}"
            for i, ch in enumerate(text)
            if unicodedata.category(ch) == "Cf"]


# A YAML comment starts at a # that begins the line or follows whitespace.
COMMENT = re.compile(r"(?:^|\s)#(.*)$")


def comments(text: str):
    """Yield (line, text) for each run of comments in servers.yaml.

    PyYAML drops comments, so prose() never sees them, but the agent reads the raw
    file. Consecutive comment lines are joined, so a phrase split across lines is
    still caught. A ' #' inside a quoted value is read as a comment too; that only
    rechecks text the prose check already covers.
    """
    start, run = 0, []
    for n, line in enumerate(text.splitlines() + [""], 1):
        m = COMMENT.search(line)
        if m and line.lstrip().startswith("#"):
            start = start or n
            run.append(m.group(1).strip())
            continue
        if run:
            yield start, " ".join(run)
            start, run = 0, []
        if m:
            yield n, m.group(1).strip()


def prose(data: dict):
    """Yield (where, text) for every human-written string in the catalog."""
    for key, title in (data.get("categories") or {}).items():
        yield f"categories.{key}", str(title)
    for s in data.get("servers") or []:
        for field, value in s.items():
            if field in NOT_PROSE:
                continue
            for v in value if isinstance(value, list) else [value]:
                if isinstance(v, str):
                    yield f"{s.get('name', '?')}.{field}", v


def check(root: Path) -> list[str]:
    errors = []
    catalog = root / "servers.yaml"
    files = [p for p in (root / "skill").rglob("*") if p.is_file()] + [catalog]
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        errors += [f"::error file={p.relative_to(root)}::{hit}" for hit in invisible(text)]

    raw = catalog.read_text(encoding="utf-8")
    for where, text in prose(yaml.safe_load(raw) or {}):
        m = INSTRUCTION.search(text)
        if m:
            errors.append(f"::error file=servers.yaml::{where}: reads like an instruction "
                          f"to an agent ({m.group(0)!r}); a catalog entry should only describe")
    for line, text in comments(raw):
        m = INSTRUCTION.search(text)
        if m:
            errors.append(f"::error file=servers.yaml,line={line}::comment reads like an "
                          f"instruction to an agent ({m.group(0)!r}); the skill has the agent "
                          f"read this file, comments included")
    return errors


def main() -> int:
    errors = check(ROOT)
    print("\n".join(errors) or "No hidden or instruction-like text.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
