#!/usr/bin/env python3
"""Reject hidden or instruction-like text in files that reach an agent's context.

    python scripts/check_text.py

skill/ is installed into ~/.claude/skills, so SKILL.md lands in a user's system
prompt, and the skill has the agent `cat servers.yaml`. Text in either file is
read by a model, and servers.yaml text is written by outside contributors.

Two checks:
  invisible   zero-width, bidi-override and Unicode tag characters, in every file
              under skill/ and in servers.yaml. They render as nothing but a model
              reads them. Exact: any hit is an error.
  instruction phrases that address an agent rather than describe a server, in the
              text fields of servers.yaml (not skill/, which is instructions by
              design). Heuristic: it misses paraphrases and can flag an odd but
              harmless description. Reword the entry rather than the pattern.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# Zero-width, bidi overrides, and the tag block (U+E0000-E007F) used to smuggle
# instructions past a human reviewer.
INVISIBLE = {
    "\u200b": "ZERO WIDTH SPACE",
    "\u200c": "ZERO WIDTH NON-JOINER",
    "\u200d": "ZERO WIDTH JOINER",
    "\u2060": "WORD JOINER",
    "\ufeff": "ZERO WIDTH NO-BREAK SPACE",
    "\u202a": "LRE", "\u202b": "RLE", "\u202d": "LRO",
    "\u202e": "RLO", "\u2066": "LRI", "\u2067": "RLI",
    "\u2068": "FSI", "\u061c": "ARABIC LETTER MARK",
}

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
    return [f"{INVISIBLE.get(ch) or unicodedata.name(ch, 'TAG CHAR')} at offset {i}"
            for i, ch in enumerate(text)
            if ch in INVISIBLE or 0xE0000 <= ord(ch) <= 0xE007F]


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

    for where, text in prose(yaml.safe_load(catalog.read_text(encoding="utf-8")) or {}):
        m = INSTRUCTION.search(text)
        if m:
            errors.append(f"::error file=servers.yaml::{where}: reads like an instruction "
                          f"to an agent ({m.group(0)!r}); a catalog entry should only describe")
    return errors


def main() -> int:
    errors = check(ROOT)
    print("\n".join(errors) or "No hidden or instruction-like text.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
