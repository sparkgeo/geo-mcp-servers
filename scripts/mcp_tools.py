#!/usr/bin/env python3
"""Fingerprint the tool list a hosted MCP server serves. Advisory.

    python scripts/mcp_tools.py URL     print the fingerprint, for checking an endpoint

Run by verify.yml's drift job for entries with an `mcp_endpoint`. A hosted
server has no source to scan: what an agent trusts is the tool list it is
handed (names, descriptions, input schemas), and the operator can change it
at any time. Each tool is hashed, so the drift job can tell when the list
changes after a human approved it. Tool text is attacker-controlled, so only
hashes and counts leave this module, never names or descriptions.

Speaks both MCP eras over Streamable HTTP: a modern (2026-07-28, stateless)
tools/list first, then the legacy initialize handshake if that fails, as the
spec's backward-compatibility section describes. No tool is ever called.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time

import httpx

MODERN = "2026-07-28"
LEGACY = "2025-06-18"
CLIENT = {"name": "geo-mcp-servers-drift", "version": "1"}
TIMEOUT = 20      # seconds per request, including a slow-dripping stream
MAX_BYTES = 4_000_000
MAX_PAGES = 20


class Failed(Exception):
    """A fixed, non-attacker-controlled reason the list could not be read."""


def _message(resp: httpx.Response, want_id: int) -> dict:
    """Read one JSON-RPC response from a JSON or SSE body, within the limits."""
    deadline = time.monotonic() + TIMEOUT
    kind = resp.headers.get("content-type", "").split(";")[0].strip().lower()
    buf = b""
    for chunk in resp.iter_bytes():
        buf += chunk
        if len(buf) > MAX_BYTES or time.monotonic() > deadline:
            raise Failed("response too large or too slow")
        if kind == "text/event-stream":
            # Events end with a blank line; each data: line holds one message.
            *done, buf_tail = buf.replace(b"\r\n", b"\n").split(b"\n\n")
            for event in done:
                data = b"\n".join(line[5:].lstrip() for line in event.split(b"\n")
                                  if line.startswith(b"data:"))
                try:
                    msg = json.loads(data) if data else None
                except ValueError:
                    continue
                if isinstance(msg, dict) and msg.get("id") == want_id:
                    return msg
            buf = buf_tail
    if kind == "application/json":
        try:
            msg = json.loads(buf)
        except ValueError:
            raise Failed("invalid JSON") from None
        if isinstance(msg, dict):
            return msg
    raise Failed("no JSON-RPC response")


def _post(client: httpx.Client, url: str, body: dict, headers: dict) -> tuple[httpx.Response, dict | None]:
    h = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json",
         "Mcp-Method": body["method"], **headers}
    with client.stream("POST", url, json=body, headers=h) as resp:
        if resp.status_code in (401, 403):
            raise Failed("auth required")
        if "id" not in body:
            return resp, None
        if resp.status_code > 400:  # 400 carries a JSON-RPC error worth reading
            raise Failed(f"HTTP {resp.status_code}")
        return resp, _message(resp, body["id"])


def _list(client: httpx.Client, url: str, headers: dict, meta: dict | None) -> list[dict]:
    tools, cursor = [], None
    for page in range(MAX_PAGES):
        params: dict = {}
        if meta:
            params["_meta"] = meta
        if cursor:
            params["cursor"] = cursor
        _, msg = _post(client, url, {"jsonrpc": "2.0", "id": 10 + page, "method": "tools/list",
                                     "params": params}, headers)
        result = msg.get("result")
        if not isinstance(result, dict) or not isinstance(result.get("tools"), list):
            raise Failed("tools/list returned no tool list")
        tools += [t for t in result["tools"] if isinstance(t, dict)]
        cursor = result.get("nextCursor")
        if not cursor:
            return tools
    raise Failed("too many pages")


def _modern(client: httpx.Client, url: str) -> list[dict]:
    meta = {"io.modelcontextprotocol/protocolVersion": MODERN,
            "io.modelcontextprotocol/clientCapabilities": {},
            "io.modelcontextprotocol/clientInfo": CLIENT}
    return _list(client, url, {"MCP-Protocol-Version": MODERN}, meta)


def _legacy(client: httpx.Client, url: str) -> list[dict]:
    resp, msg = _post(client, url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": LEGACY, "capabilities": {}, "clientInfo": CLIENT}}, {})
    result = msg.get("result") if msg else None
    if not isinstance(result, dict):
        raise Failed("initialize failed")
    headers = {"MCP-Protocol-Version": str(result.get("protocolVersion") or LEGACY)}
    if resp.headers.get("mcp-session-id"):
        headers["Mcp-Session-Id"] = resp.headers["mcp-session-id"]
    _post(client, url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, headers)
    return _list(client, url, headers, None)


def fingerprint(tools: list[dict]) -> dict[str, str]:
    """{tool name hash: tool hash}. Both hashed: names are attacker text too.
    _meta is left out, as servers may vary it per request."""
    out = {}
    for t in tools:
        body = json.dumps({k: v for k, v in t.items() if k != "_meta"}, sort_keys=True,
                          ensure_ascii=True, separators=(",", ":"))
        name = hashlib.sha256(str(t.get("name")).encode()).hexdigest()[:16]
        out[name] = hashlib.sha256(body.encode()).hexdigest()[:16]
    return out


def tools_state(url: str, transport: httpx.BaseTransport | None = None) -> dict:
    """{"tools": fingerprint} or {"tools_error": reason}; never raises."""
    try:
        with httpx.Client(timeout=TIMEOUT, follow_redirects=False, transport=transport) as client:
            try:
                tools = _modern(client, url)
            except Failed as exc:
                if str(exc) == "auth required":
                    raise
                tools = _legacy(client, url)
        return {"tools": fingerprint(tools)}
    except Failed as exc:
        return {"tools_error": str(exc)}
    except httpx.TimeoutException:
        return {"tools_error": "timeout"}
    except httpx.HTTPError:
        return {"tools_error": "connection failed"}


def diff(old: dict[str, str], new: dict[str, str]) -> str | None:
    """'1 added, 0 removed, 2 changed', or None if the lists match."""
    added = len(new.keys() - old.keys())
    removed = len(old.keys() - new.keys())
    changed = sum(1 for k in old.keys() & new.keys() if old[k] != new[k])
    if not (added or removed or changed):
        return None
    return f"{added} added, {removed} removed, {changed} changed"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(tools_state(sys.argv[1]), indent=2))
