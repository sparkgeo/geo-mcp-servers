# Security policy

## Scope

This policy covers this repository:

- The catalog files (`servers.yaml`, the generated README, `health.json`).
- The scripts in `scripts/`.
- The agent skill in `skill/`.
- The GitHub Actions workflows in `.github/`.

It does not cover the MCP servers in the catalog. We list those servers; we do not maintain, audit or vouch for them. Report a vulnerability in a listed server to its operator, through the contact on its own repository or website.

If a catalog entry is wrong (for example, it points to the wrong repository, or a server's repository or domain has changed hands), open an issue so we can fix or remove the entry.

## Report a vulnerability

Do not open a public issue for a vulnerability in this repository.

Report it privately through GitHub: go to the [Security tab](https://github.com/sparkgeo/geo-mcp-servers/security) and select **Report a vulnerability**, or use [this link](https://github.com/sparkgeo/geo-mcp-servers/security/advisories/new).

Include:

- What the problem is and which file or workflow it is in.
- How to reproduce it.
- What an attacker could do with it.

## What happens next

The maintainers will acknowledge your report within 7 days, tell you whether we accept it, and keep you updated while we fix it. When the fix is merged, we will publish a security advisory and credit you, unless you ask us not to.

## Supported versions

Only the `main` branch is supported. There are no releases.
