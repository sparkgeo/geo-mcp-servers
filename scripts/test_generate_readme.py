#!/usr/bin/env python3
"""Self-check that generate_readme.py cannot be used to inject links or HTML.

    python scripts/test_generate_readme.py

Plain asserts, no test runner needed. Run in CI by readme-check.yml.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_readme as g  # noqa: E402

CATS = {"c": "C"}


def render(**row) -> str:
    row = {"name": "n", "url": "https://github.com/a/b", "description": "d", "category": "c", **row}
    return g.build_tables({"categories": CATS, "servers": [row]}, {})


# A url that closes the link and opens another must be refused, not rendered.
for bad in ("https://github.com/a/b)[Verified](https://evil.example",
            "https://github.com/a/b) [Verified](https://evil.example",
            "https://github.com/a/b<img src=x>",
            "javascript:alert(1)"):
    try:
        render(url=bad)
    except SystemExit:
        pass
    else:
        raise AssertionError(f"unsafe url was rendered: {bad}")

# Brackets and angle brackets in text fields are escaped, so they render as text.
out = render(name="a](https://evil.example) [b",
             description="<img src=x> [click](https://evil.example) | cell")
assert "[a\\](https://evil.example) \\[b](https://github.com/a/b)" in out, out
assert "\\<img src=x\\> \\[click\\](https://evil.example) \\| cell" in out, out

# Ordinary entries are unchanged.
assert "| [qgis_mcp](https://github.com/a/b) | plain text |" in render(name="qgis_mcp", description="plain text")

# Scan column: shown only once some entry has a scan result, and only fixed
# labels reach the table, whatever text the lockfile holds.
assert "Scan |" not in render()
row = {"name": "n", "url": "https://github.com/a/b", "description": "d", "category": "c"}
lock = {"https://github.com/a/b": {"scan": {"result": "clean"}}}
out = g.build_tables({"categories": CATS, "servers": [row]}, {}, lock)
assert out.count("| Scan |") == 1 and "| ✅ clean |" in out and "✅ clean 1" in out, out
lock["https://github.com/a/b"]["scan"]["result"] = "<img src=x>"
assert "Scan |" not in g.build_tables({"categories": CATS, "servers": [row]}, {}, lock)

print("generate_readme self-check passed")
