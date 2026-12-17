# Contributing

This list is generated. **Do not edit the tables in `README.md` directly** —
they are overwritten by the generator.

## What we list

The catalog lists MCP servers whose main purpose is geospatial work:

- geospatial data and catalogs, including location-intelligence data products
- location services such as geocoding, place search and routing
- GIS processing, spatial databases and desktop GIS integration
- mapping, earth observation, weather and tracking
- reality capture: survey scans and point clouds, including tools that measure
  them in the scan's own frame without geographic coordinates

The test is that the server is an overtly geospatial tool or data source.

Directories for one activity or business type, such as a finder for music
venues or gyms, go in their own category, **Specialist location directories**
(`directory`), so they do not crowd the core geospatial categories. To be
listed there, a directory must:

- be published by whoever runs the data (`official: true`, verifiable through
  the vendor's GitHub org or domain), and
- have searching places by location as its main function.

A general-purpose server whose main job is **not** geospatial — a web
search/scrape server, a general data platform, a toolkit — goes in **General
tools with geospatial capability** (`general_tools`), not in a core category it
would otherwise crowd. To be listed there, the server must expose **real,
named geospatial tools** (for example GIS layer, STAC, geocoding or parcel
tools), not merely be capable of returning geographic text. Describe those
tools in the entry so a reader can see what the geospatial surface actually is.

We do not list:

- **Servers whose data use breaks the provider's terms**, such as scrapers of
  commercial map services.
- **Servers we cannot verify.** The source repo, or for a hosted server a page on
  the vendor's own domain, must exist and describe the server.
- **Servers from platforms whose main activity is publishing unverified claims
  about identifiable people**, such as public investigation or case-file
  platforms, even when they expose some geospatial tools.

A listing is not an endorsement or a recommendation. We check that a server
exists, can be verified and does geospatial work. We do not audit its code,
security, data accuracy or operator, and we are not responsible for its content
or behaviour. Our automated checks exist to keep the list accurate, not to
assess servers.

If you are not sure whether a server fits, open a
[New server issue](../../issues/new?template=new-server.yml) and ask.

## Add a server

1. Open [`servers.yaml`](servers.yaml).
2. Append an entry under `servers:`:

   ```yaml
     - name: Example Geo MCP
       url: https://github.com/someone/example-geo-mcp
       description: One line on what it does.
       category: geocoding        # see the `categories:` map at the top of the file
       author: Someone
       language: Python
       official: false            # true only for vendor/official servers
       tags: [geocoding, places]
       added: 2026-08-02
   ```

3. Regenerate the README:

   The first time, create a virtual environment with the pinned dependencies:

   ```bash
   python3 -m venv .venv
   ./.venv/bin/pip install --require-hashes -r requirements.txt
   ```

   Then, every time:

   ```bash
   ./.venv/bin/python scripts/generate_readme.py
   ```

   To refresh the **Health** column (needs the `gh` CLI, authenticated), run the
   health check first — it rewrites `health.json`, which the generator reads:

   ```bash
   ./.venv/bin/python scripts/check_health.py && ./.venv/bin/python scripts/generate_readme.py
   ```

4. Commit `servers.yaml`, `README.md` (and `health.json` if you refreshed it).

> CI runs `generate_readme.py --check` on every PR — if you edit `servers.yaml`
> but forget to regenerate, the check fails. Just run the generator and commit.

## Rules of thumb

- **One canonical URL**, preferably the GitHub repo.
- Pick the closest existing `category`. Add a new category (in `servers.yaml`)
  only if several servers would share it.
- Keep `description` to a single line, present tense, no trailing period needed.
- Mark `official: true` only when the vendor/owner of the underlying service
  publishes it (e.g. Mapbox's own MCP server).
- Mark `experimental: true` only when the author's own materials call the server
  beta, a test or pre-release, experimental, or untested on real software. Use
  `watch: true` instead if it is not generally available yet.

## No-code option

Not comfortable with YAML? Open a
[New server issue](../../issues/new?template=new-server.yml) with the details
and a maintainer will add it.
