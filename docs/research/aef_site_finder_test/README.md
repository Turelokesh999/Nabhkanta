# Site finder test (20 Dec 2026)

A one-off test, not part of the pipeline. It checks whether AlphaEarth satellite embeddings can find a known dumpsite inside a 6 km box. Results are in `docs/research/finals_feature_proposal.md`, section 2.

## Run it again

Run everything from one empty working folder.

1. Download the footprint index (about 800 MB): `curl -o idx.csv https://data.source.coop/tge-labs/aef/v1/annual/aef_index.csv`
2. Keep only India. Write the rows whose `wgs84_*` box overlaps longitude 67–98 and latitude 6–36 to `india.csv`, using the columns `path,year,crs,utm_west,utm_south,utm_east,utm_north,w,s,e,n`.
3. Copy `data/sites/boundaries.geojson` into the folder.
4. Run `python fetch20.py 2018`. It downloads a 6 km box for each outline, moved up to about 2 km off-centre with seed 7, into `cache/`. This takes about 5 minutes per site, 5 sites at a time.
5. Run `python evaluate.py 2018`. This is the leave-one-site-out search: it trains on 19 outlines and searches for the 20th.
6. Run `python strict.py`. This is the stricter score: is the best spot within 100 m of the real outline?

No account or key is needed. Data: "The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind." Licence: CC BY 4.0. Copy used: Source Cooperative `tge-labs/aef`, which is not officially supported by Google.
