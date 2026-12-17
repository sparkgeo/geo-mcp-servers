# Geospatial MCP landscape: strategic overview

Snapshot of the catalog on 2026-12-17: 133 servers, health checked 2026-12-14.
The tables in `README.md` are generated and stay current. This file is a hand-written analysis and does not update itself, so re-run the numbers before relying on them later.

## Summary

The catalog shows a market that is broad but uneven. Everyday location tasks (geocoding, routing, place search, weather) are well covered, mostly by open-source servers over OpenStreetMap and public data. Commercial value is concentrating in two places: hosted servers run by data vendors, and the large mapping platforms, which now publish their own servers. Analysis-heavy work (spatial databases, desktop GIS, geoprocessing) has fewer servers and almost no vendor involvement. Some capability areas have no servers in the catalog at all.

| Measure | Value |
| --- | --- |
| Servers | 133 across 14 categories |
| Access | 52 open · 9 free · 62 commercial · 10 paywalled |
| Published by the vendor (`official`) | 64 (48%) |
| Health | 66 active · 41 hosted · 21 stale · 2 pending · 2 archived · 0 unreachable · 1 added since the check |
| Marked experimental (🧪) | 8 |
| Deployment | 56 local · 42 hosted · 20 local+hosted · 6 self-hosted · 1 add-in · 8 unknown |
| Usable from web clients (hosted or local+hosted) | 62 (47%) |
| Implementation language, where known | Python 43 · TypeScript 27 · JavaScript/Node 5 · other 6 |

## Coverage by category

| Category | Servers | Open or free | Commercial or paywalled | Official | Stale, archived or unreachable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Geocoding & place search | 21 | 9 | 12 | 9 | 5 |
| Maps, tiles & commercial platforms | 19 | 0 | 19 | 13 | 6 |
| Remote sensing (STAC / EO) | 18 | 7 | 11 | 9 | 3 |
| Weather & climate | 13 | 13 | 0 | 2 | 2 |
| Geospatial data access & catalogs | 13 | 7 | 6 | 11 | 0 |
| Desktop & enterprise GIS | 11 | 6 | 5 | 0 | 3 |
| GIS / geoprocessing toolkits | 9 | 7 | 2 | 3 | 0 |
| Parcels & property | 6 | 0 | 6 | 5 | 0 |
| Aviation & maritime tracking | 6 | 3 | 3 | 1 | 1 |
| Other (IP geolocation, reality capture, misc) | 6 | 2 | 4 | 4 | 2 |
| Spatial databases | 3 | 2 | 1 | 1 | 0 |
| Routing, isochrones & navigation | 4 | 3 | 1 | 2 | 1 |
| Specialist location directories | 3 | 2 | 1 | 3 | 0 |
| General tools with geospatial capability | 1 | 0 | 1 | 1 | 0 |

The category counts understate some capabilities. Routing is the clearest case: only 4 servers sit in the routing category, but 18 servers carry the `routing` tag, because most mapping platforms bundle routing with geocoding and search. Two routing entries are published by their vendors: à portée (walking, cycling and transit travel times to everyday places across Canada) and Trieste Datum (step-free walking routes and isochrones over 0.5 m LiDAR for one city, Trieste).

## Patterns

### Commodity location services are saturated

Geocoding, reverse geocoding, place search and routing appear in more servers than any other capability: 27 servers carry the `geocoding` tag. Eight of the 21 geocoding servers build on OpenStreetMap services (Nominatim or Overpass), and they overlap heavily. Five of the 21 are stale. A new geocoding server adds little unless it brings different data or a different way of working, such as Overture places (PlaceRoot), US address verification and postal enrichment (Smarty, Zip-Codes.com), paid batch geocoding with multi-stop routing (Geloky), AI repair of messy addresses (BuddyGeo) or fully offline lookups from a local file (GridPin, the catalog's first offline geocoder).

### The major platforms have arrived, with gaps

13 of the 19 mapping-platform servers are official, including Mapbox, TomTom, MapQuest, CARTO, Felt, Geobble, Cesium and an Esri beta. Two large ecosystems still depend on community work:

- **Google Maps** has four entries and none is official. The reference server has been archived, and the remaining three are community wrappers.
- **Esri / ArcGIS** has seven entries across categories. One is an official beta (ArcGIS Location Services). The rest are community servers or third-party platforms, including both ArcGIS Pro integrations.

Being official does not guarantee upkeep. The Baidu, Foursquare and Stadia Maps servers are official but stale.

Vendors are also starting to replace community wrappers of their own APIs. Geoapify now publishes an official hosted server, which sits beside the older community server for the same API. That community server is stale. In November 2026 the community IPinfo server was archived, leaving IPinfo's own hosted server in its place.

### Data vendors prefer hosted servers

Of the 42 hosted servers, nearly all come from vendors selling data or a platform: parcel, zoning and property data (Regrid, Landstats, MAIA, Pluia, BatchData), imagery (Vexcel, Planet, Planetary Computer Pro, SkyWatch), address and postal data (Smarty, Zip-Codes.com), location services (Geoapify, Geloky, Mapricot), travel-time and accessibility data (à portée, Trieste Datum), US place and demographic data (Isotach, Propheus Digital Atlas), climate data (Climatch), mobility and foot-traffic data (Factori), mineral-exploration data (geoDB), geotagged photos (Fotoshi), specialist directories (No Stairs Please, OpenMapp, RestoSignals) and cloud GIS and geodata storage (CARTO, Felt, GIS Cloud, Geobble, Geobox). A hosted server keeps the vendor's data and API keys on their side and lets them update tools without users reinstalling anything. We expect this to become the default delivery model for commercial geodata, and recent additions bear that out: six of the seven servers added between 2026-10-16 and 2026-10-29 are hosted servers published by the vendor, and of the thirteen added from then to 2026-12-05, eleven are published by their vendors and eight are hosted. Of the eight added since, six are vendor-published and four are hosted. It also changes what the catalog can check: a hosted server has no source code to scan, so trust rests on the vendor's domain.

### Where servers run

Every entry records a `deployment` value: where the server runs and who runs it.

| Deployment | Servers | Official | Community | What it means for the user |
| --- | ---: | ---: | ---: | --- |
| Local | 56 | 13 | 43 | Install it; your client starts it on your machine. Needs a desktop client. |
| Hosted | 42 | 40 | 2 | Connect to the vendor's URL. Works from web clients; queries go to the vendor. |
| Local + hosted | 20 | 9 | 11 | Run it yourself, or use a public endpoint someone else runs. |
| Self-hosted | 6 | 0 | 6 | Deploy it as an HTTP service yourself. |
| Add-in | 1 | 0 | 1 | Runs inside a desktop application (ArcGIS Pro). |
| Unknown | 8 | 2 | 6 | The README does not say. |

Vendors host and the community ships local servers. More than six in ten official servers (40 of 64) are hosted, while six in ten community servers (43 of 69) run locally. Only 62 servers, 47% of the catalog, can be used from a web client such as claude.ai without installing anything.

Half of the public endpoints in the local + hosted group come from two community operators, not from the data vendors. Pipeworx runs gateway endpoints for six servers (MapTiler, Nominatim, what3words, OSRM, ATTOM and EarthScope), and cyanheads runs public instances of four (OpenStreetMap, Open-Meteo, OpenAQ and NOAA Marine). These are convenient, but a user's queries then go to a third party that is neither the user nor the data provider.

Maintenance follows the same split. 15 of the 21 stale servers are local, and 19 of the 20 local + hosted servers are active, because someone has to keep a public endpoint running. The twentieth, DC Hub, moved its source to GitLab and its entry now links its hosted endpoint, so the check reports it as hosted. Hosted servers fail differently: they cannot go stale, but they can go down. The 2026-12-01 check found Climatch's page returning HTTP 502, a server-side error; it was back by the 2026-12-04 check, and every hosted server responded again on 2026-12-14. The daily drift check then caught a second Climatch outage: HTTP 502 on 2026-12-15 and a timeout on 2026-12-16, back on 2026-12-17. Factori timed out on 2026-12-15 and recovered the next day. Two outages in one month is worth watching: a hosted server that is down has no local fallback.

By category, the pattern follows the work. Desktop GIS and geoprocessing toolkits are almost entirely local, because they drive software or data on the user's machine. Parcels and property data is entirely remote, because the value is the vendor's dataset.

### Earth observation is the most commercially varied area

Remote sensing has the widest spread of access models in the catalog: open STAC and NASA/ESA access, Earth Engine wrappers, imagery marketplaces (SkyFi, SkyWatch), and paid-only vendor platforms. Three of the catalog's ten paywalled servers are here. Newer entries go beyond search and download to embeddings and similarity search (LGND) and array-data queries over Zarr (Arraylake), which suggests the area is moving from data access towards analysis. Google Earth Engine is the weak spot: all three Earth Engine servers in the catalog are community projects, and all three are now stale, two of them since November 2026. Discovery is improving too: AWS now publishes an official server for its Registry of Open Data, which finds datasets with STAC endpoints and previews public S3 buckets. eo-mcp, a community server added in December, combines STAC search across AWS, NASA and Copernicus with streaming band math on cloud-optimised GeoTIFFs.

### Weather is open and US-heavy

All 13 weather servers are open or free. Most of them draw on NOAA and the US National Weather Service, or on Open-Meteo for global coverage. Outside the US, only Canada has a national service in the catalog. European services such as ECMWF open data, DWD and the Met Office do not appear, except through Open-Meteo's ERA5 data. A search for European options on 2026-10-15 found no official servers: Rainbow.ai offers a precipitation nowcasting API but no MCP server, and the one Buienradar server is a small, unmaintained community project. Climatch, added in November 2026, broadens the category beyond forecasts: it serves global monthly climate normals for 31,000+ towns, with similar-climate search and crop suitability. It has been unreachable twice this month, from 2026-12-01 to 2026-12-04 and on 2026-12-15 and 2026-12-16.

### Analysis tools are thin and community-built

Spatial databases (3 servers), desktop GIS (11) and geoprocessing toolkits (9) together make up less than a fifth of the catalog. No desktop GIS server is official: all five QGIS servers and both ArcGIS Pro servers come from the community. The newest, gis-agent-bridges, is a single community project with bridges for nine desktop packages, including SuperMap, GeoScene and MapGIS, which the catalog did not cover before; by its own account, most of those bridges have not yet been tested against the real software. Columbus, a community desktop app with an MCP server, adds governed access to enterprise geodatabases (Oracle, SQL Server, file geodatabases), with per-source permissions, sandboxed scripts and an audit log, but is also a test release. For agents that do GIS analysis beyond lookups, this is the least mature part of the market and the most open to new work.

### Maturity is now marked

Health shows whether a server is maintained, not whether it is ready. Since November 2026 the catalog marks servers whose authors call them beta, a test release or experimental with 🧪. Eight carry the mark: gis-agent-bridges, Columbus, eo-mcp, Humboldt GeoAI, the ArcGIS Location Services beta, the Planet beta, LGND Developer and AWS's RODA server. Four of the eight are vendor-published, so early releases are not only a community habit; vendors are shipping MCP servers before they are stable.

### Two side categories: specialist directories and general tools

In November 2026 the catalog added a category for directories of one kind of place, after two such servers were submitted: OpenMapp (Brazilian Jiu-Jitsu gyms in the US) and No Stairs Please (independent live-music venues in the US and British Columbia). Location is a filter in these servers rather than their purpose, so they sit apart from the core geospatial categories. To be listed, a directory must be published by whoever runs the data and must have location search as its main function. A third, RestoSignals, followed in December: upcoming US restaurant and bar openings found by state or city from public liquor-licence and permit records. All three are hosted and published by their vendors; two are free and RestoSignals is commercial. If more arrive, they will show how far location search is spreading into services that are not geospatial products in themselves.

A second side category, General tools with geospatial capability, followed later that month for general-purpose servers that expose real geospatial tools. Its first entry is Firecrawl, a web search and scraping server whose Alexandria tools reach public ArcGIS layers, Earth Search STAC imagery, addresses and building footprints. Keeping such servers separate stops general tools from crowding the core categories while still recording where geospatial capability turns up.

In December 2026 the catalog widened its scope to reality capture: survey scans and point clouds, including tools that measure them in the scan's own frame without geographic coordinates. The first entry is CADground, from Flatlogic and Optelos, which opens E57, PLY, PCD and LAZ/COPC scans, measures captured geometry and rebuilds it as editable CAD. These sit under Other for now; a dedicated category can follow if more arrive.

## Gaps

These capabilities have no dedicated server in the catalog. Some may exist but not be listed yet, so each gap is a prompt to search before it is a conclusion.

| Capability | What the catalog has today |
| --- | --- |
| Public transit (GTFS, schedules, real-time) | Transit travel times to everyday places in Canada (à portée); no schedules or real-time data |
| Fleet and logistics optimisation (vehicle routing, dispatch) | Trip optimisation inside OSRM MCP only |
| Cloud warehouse spatial SQL (BigQuery, Snowflake, Databricks) | Wherobots (Apache Sedona), warehouse access through CARTO and Felt, and DuckDB queries over GeoParquet in Geobox storage |
| Natural hazards (wildfire, flood, earthquake) as a focus | 2D flood simulation in Hydrata (paid runs); flood and hazard lookups for US places in Isotach; natural-risk lookups inside TerraLab; wildfire inside weather-mcp; earthquakes inside God's Eye View and the EarthScope server |
| Demographics and census data | US demographics, income and housing down to block group in Propheus Digital Atlas (commercial); census tract demographics in Zip-Codes.com, population estimates in TerraLab, mobility-derived demographics in Factori (paid), and census enrichment inside Smarty |
| Elevation and terrain as a service | Spread across MapTiler, TerraLab, MapSmith and Open-Meteo |
| 3D, point clouds and digital twins | Cesium, one module of the Kiro power pack, a LiDAR walking twin of one city (Trieste Datum), and survey-scan measurement and CAD reconstruction (CADground), which works in the scan's own frame without georeferencing |
| Parcels and property outside the US and Canada | French zoning rules (Pluia) and French cadastral parcels (TerraLab); no ownership or valuation data |
| National weather services outside North America | Nothing (see above) |

## Implications

For someone choosing servers: the catalog lists servers without recommending them, so the choice and the review are yours. Commodity lookups are widely available, so data quality, licence and vendor support tend to separate them more than features do. Official status, health and the 🧪 mark tell you who publishes a server, whether it is maintained and whether its author calls it stable. Check `deployment` first: if you work in a web client, only the hosted and local + hosted servers are open to you, and for any public endpoint, check who runs the domain.

For someone building servers: the open opportunities are in analysis and in under-served data. Desktop GIS automation, cloud warehouse spatial SQL, transit, and hazard data beyond flood modelling have the clearest demand and the least supply. Another OSM geocoder does not.
