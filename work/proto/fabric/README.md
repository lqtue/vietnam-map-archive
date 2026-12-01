# Temporal Fabric, Saigon

A browser viewer that stacks seven georeferenced Saigon sheets (1882 to 1968) in 3D by year, so a
place can be followed from map to map. Prototype; nothing here ships in the app.

| File | What it is |
|---|---|
| `index.html`, `viewer.js`, `sidebar.js`, `place-context.js` | The viewer (three.js from a CDN; scans from the public IIIF server) |
| `journey.html` | A second page, "How the archive grew" |
| `build.py` | Builds `layers.json`: each sheet placed from its own Allmaps control points, never registered to another sheet; label links between sheets |
| `enrich.py` | Builds `places.json`: OSM, Wikidata and Wikipedia context for legend chains (a site match, not an identity) |
| `layers.json`, `places.json`, `.osm-cache.json` | Generated, gitignored. Run `build.py`, then `enrich.py` |

Run it from this folder with any static server, for example `python3 -m http.server`.

The published copy of this prototype swaps the IIIF requests for 800 px JPEGs kept beside the page,
because a published page may not load images from another site.
