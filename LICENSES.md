# Licences and attribution

This repository combines my own work with third-party data and with results produced by a third-party model.
I license only my own original work. Third-party material keeps its own licence, and I grant no licence for
model-derived outputs whose status is uncertain.

*This is a good-faith summary, not legal advice. Where it differs from a licence text, the licence text applies.*

## 1. Overview

| Category | What it covers | Licence |
|---|---|---|
| A. My code | `*.py` (including `qgis/` and `tools/`), the code cells of `geochange_nl.ipynb` and `segmentation_colab.ipynb`, the HTML/JavaScript code of the review tool and the interactive map template | [MIT](LICENSE) |
| B. My documentation, figure design and judgements | `README.md`, `LICENSES.md`, `docs/` (text), the markdown text of the notebooks; my own contribution to figures, close-ups and maps (layout, cartography, annotation, captions); my manual validation judgements (the human fields in `outputs/validation/human_validation_results.csv` and wherever they are copied) | [CC BY 4.0](licenses/CC-BY-4.0.txt) |
| C. Third-party data | aerial imagery, BAG, metadata records (section 2) | their own licences |
| D. Model-derived outputs | building outlines produced with SAM 3 and files that reproduce them (section 3) | no licence granted by me; subject to the SAM License and the imagery licence |

Figures, close-ups, the interactive map and the review tool mix B, C and D: my CC BY 4.0 grant covers only my own
contribution, not the aerial imagery, BAG geometry or AI outlines they show.

Suggested attribution for my work: *GeoChange NL by Kleber Pereira — code MIT, documentation and figures
CC BY 4.0 (own contribution only).*

## 2. Third-party data (category C)

| Source | Where | Licence | Required attribution and notes |
|---|---|---|---|
| PDOK Luchtfoto RGB, Beeldmateriaal Nederland, 2022 and 2026 8 cm orthophotos | `data/raw/aerial_*_orthoHR.tif`, `data/processed/aerial_*_16cm*.tif`, `outputs/interactive/*.webp`, and as image content in figures, close-ups, previews, the map and the review tool | CC BY 4.0. The dataset metadata (Nationaal Georegister, stored in `data/raw/metadata/`) states "Geen beperkingen" (no restrictions) and "Naamsvermelding verplicht, Beeldmateriaal.nl" (attribution required). | Attribution "Beeldmateriaal.nl". Changes made: assembled from WMS tiles and stored as GeoTIFF, clipped to the study area, resampled to 16 cm, re-encoded as WebP in Web Mercator for the map, and shown with overlays in figures. |
| BAG (Basisregistratie Adressen en Gebouwen), Kadaster via PDOK OGC API | `data/raw/bag_pand_raw.gpkg`, `data/processed/bag_pand_aoi.gpkg`, BAG attributes and outlines in `outputs/` and `qgis/` | Public Domain Mark 1.0, as declared by the PDOK API | none required; given as good practice: "BAG: Kadaster / PDOK". Filtered by status and clipped to the study area. |
| Metadata records (NGR XML, PDOK WMS capabilities, PDOK API landing page) | `data/raw/metadata/` | not stated in the records | stored unchanged for provenance; no licence granted by me |
| Basemaps (loaded online by the map, not stored here) | `outputs/interactive/geochange_nl.html` | OpenStreetMap: ODbL; BRT Achtergrondkaart (Kadaster via PDOK): CC BY 4.0 | "© OpenStreetMap contributors"; "Kadaster / PDOK" |

Use of these data does not imply endorsement by Beeldmateriaal Nederland, Kadaster or PDOK.

## 3. SAM 3 and model-derived outputs (category D)

- SAM 3 (`facebook/sam3`, Meta) is licensed under the custom SAM License (version of 19 November 2025).
  A verbatim copy is in [`licenses/SAM_LICENSE.txt`](licenses/SAM_LICENSE.txt). No model weights or SAM code
  are included in this repository.
- Model-derived outputs are the AI roof instances (masks and polygons) produced with SAM 3 and everything
  that reproduces their geometry:
  - `outputs/segmentation/`, `outputs/segmentation_2022/`, `outputs/geochange_segmentation_2026.zip`,
    `outputs/geochange_segmentation_2022.zip`;
  - the GeoPackages and geometry-bearing tables in `outputs/change_detection/`, `outputs/bag_comparison/`,
    `outputs/validation/human_validation.gpkg` and `qgis/geochange_nl_qgis.gpkg`;
  - the AI outlines drawn in figures, close-ups, the map and the review tool.
- The SAM License does not say whether such outputs are "derivative works". I therefore grant no licence of my
  own for them. They are published for transparency and reproducibility. Anyone reusing them should follow the
  SAM License, credit the imagery ("Beeldmateriaal.nl") and acknowledge SAM 3.
- As the SAM License requires for published research results (section 1.b.ii), this project acknowledges the
  use of SAM 3 (Meta). The licence also excludes use for military, warfare, nuclear or espionage purposes and use
  that breaches trade controls or privacy law.
- segment-geospatial (SamGeo3), used in Google Colab and not included: MIT.

## 4. Software used (not included)

Python, GDAL, rasterio, GeoPandas, Shapely, pyproj, NumPy, pandas, SciPy, Matplotlib, Pillow, Folium (MIT),
Leaflet (BSD-2-Clause) and other Leaflet plug-ins loaded from CDNs by the interactive map, Jupyter, and QGIS
(GPL; used to build and open the project file). All are open source under their own licences.

## 5. Redistribution status

| Component | May be redistributed here? | Basis |
|---|---|---|
| My code, text, figure design, judgements | yes | my own work (MIT / CC BY 4.0) |
| Aerial imagery and derived rasters | yes, with attribution and an indication of changes | CC BY 4.0; NGR metadata: "Geen beperkingen" |
| BAG | yes | Public Domain Mark 1.0 |
| Metadata records | probably yes (published openly for reuse), licence not stated | unchanged copies for provenance |
| SAM 3 outputs | not prohibited by the SAM License; distributed with a copy of the licence | SAM License §1.a, §1.b.i–ii; status of outputs not defined |
| SAM 3 weights and code | not included | — |

## 6. Open questions

These points are not settled and should be checked before the repository is made public:

1. Status of SAM 3 outputs. The SAM License does not say whether masks and polygons produced with the model are
   "derivative works" or "SAM Materials". I include a copy of the licence, acknowledge SAM 3 and grant no licence
   of my own for the outputs, but whether publishing them is fully covered remains a judgement call.
2. Metadata records. The NGR XML records, WMS capabilities and API landing page in `data/raw/metadata/` do not
   state a licence. They are openly published service metadata, but their reuse terms are not confirmed.
3. No legal review. This overview is my own reading of the licence texts.
