# Screen of the OpenAlex search (2 Dec 2026)

Queries and raw hits: `search.py`, `hits.json` (top 25 per query, 217 unique). Screened by title and abstract.
Rule: keep a paper that places sheets or reads map text automatically and reports an error, or that bounds the error of accepted reads. Drop UAV/aerial direct georeferencing, handwriting, brain "topographic maps", map-reading education, and land-cover extraction.

Found earlier by hand (not from this search): Heitzler 2018, Anegawa 1995, Yu 2016, Vaienti 2025, Favretto 2012, Weinman 2013/2017, Graves 2006, Strauß 2016, Jaderberg 2014, Geifman 2017, Desolneux 2000, Moisan 2012.

| Year | Title | Decision |
|---|---|---|
| 2026 | Geometric Risk Control for Vision-Language Model OCR | to read: selective release for VLM OCR |
| 2026 | Human-Centred, Risk-Constrained Evaluation of Financial Document Recognition: Evidence, Critical Errors, and S | kept: one-sided bound, held-out test, framework (read) |
| 2026 | Valid Per-Field Selective Risk Control for Document Extraction: Three Failure Modes, a Validity Ladder, and Wh | kept: bounds error among accepted fields; clustering (read) |
| 2025 | Large-scale historical land use mapping in Vietnam and Laos using military topographic maps | context: same region, land use from 1:50k sheets |
| 2024 | Hyper-Local Deformable Transformers for Text Spotting on Historical Maps | to read: map text spotting |
| 2024 | Multi-class Classification with Reject Option and Performance Guarantees using Conformal Prediction | to read: conformal reject option |
| 2023 | The mapKurator System: A Complete Pipeline for Extracting and Linking Text from Historical Maps | already cited (Kim et al. 2023) |
| 2022 | Automatic Georeferencing of Topographic Raster Maps | already cited (Milleville et al. 2022) |
| 2022 | Deep Learning Detection and Recognition of Spot Elevations on Historical Topographic Maps | kept: reads printed numbers on topographic sheets (read) |
| 2021 | Automatic content‐based georeferencing of historical topographic maps | to read: symbol matching to OSM (Luft & Schiewe) |
| 2021 | Content-based Image Retrieval for Map Georeferencing | to read: same group |
| 2021 | Toponym-assisted map georeferencing: Evaluating the use of toponyms for the digitization of map collections | kept: places maps from names; error on simulated maps (read) |
| 2021 | Automatic Georeferencing of Topographic Map Sheets Using OpenCV and Tesseract | already cited (Gede & Varga 2021) |
| 2021 | Automated Extraction of Labels from Large-Scale Historical Maps | to read: label extraction and rough georef |
| 2020 | Georeferencing of Multi-Sheet Maps Based on Least Squares with Constraints—First Military Mapping Survey Maps  | to read: multi-sheet adjustment, no reading |
| 2020 | An Automatic Approach for Generating Rich, Linked Geo-Metadata from Historical Map Images | to read: text to metadata (Li et al. 2020) |
| 2019 | Deformable Part Models for Automatically Georeferencing Historical Map Images | to read: shape matching, RMSE on 20 maps |
| 2015 | Batch-adaptive rejection threshold estimation with application to OCR post-processing | to read: OCR reject threshold |
| 2010 | Automated georeference of the 1:20 000 Romanian maps under Lambert-Cholesky (1916–1959) projection system | to read: graticule lines by Radon transform |

Listed: 7 kept or already cited, 12 to read or context. The other 198 hits were dropped by the rule above (titles in `hits.json`).

Risk to the gap claim: the selective-risk papers (Lonkar, Gurram, Geometric Risk Control) do on documents what this paper does on maps. The gap is therefore stated for map processing only.
