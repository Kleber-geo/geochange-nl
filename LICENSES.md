# Licences and attribution

This repository combines my own work with third-party data, imagery and model outputs. Each part keeps its own
licence. In short: **my code is MIT, my documentation and figures are CC BY 4.0, and the source data keep their
original licences and attribution requirements.**

*This overview is a good-faith summary, not legal advice. Where it differs from the licence texts, the licence texts
apply.*

## 1. My original work

| What | Licence | Files |
|---|---|---|
| **Source code** | [MIT](LICENSE) | `*.py` (including `qgis/` and `tools/`), the code cells of `geochange_nl.ipynb` and `segmentation_colab.ipynb`, the HTML/JavaScript of the review tool and the build logic of the QGIS project |
| **Documentation and figures** | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `README.md`, `LICENSES.md`, `docs/`, the markdown text of the notebooks, `outputs/figures/`, the close-ups, the interactive map, the review tool layout, the QGIS styling and the tables and analysis results in `outputs/` |

Attribution for my work: *"GeoChange NL" by Kleber Pereira, CC BY 4.0 (documentation and figures) / MIT (code).*

Most figures, close-ups and maps **contain third-party aerial imagery and BAG geometry**. Anyone reusing them must
also give the attributions in section 2.

## 2. Third-party data and imagery

| Source | Where in this repository | Licence | Required attribution |
|---|---|---|---|
| **PDOK Luchtfoto RGB** (Beeldmateriaal Nederland), 2022 and 2026 8 cm orthophotos | `data/raw/aerial_*_orthoHR.tif`, `data/processed/aerial_*_16cm*.tif`, and as image content in figures, close-ups, the map, the review tool and the segmentation previews | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.nl). The dataset metadata (Nationaal Georegister, stored in `data/raw/metadata/`) states "Geen beperkingen" (no restrictions) and "Naamsvermelding verplicht, Beeldmateriaal.nl" | **"Beeldmateriaal.nl"** |
| **BAG** (Basisregistratie Adressen en Gebouwen), Kadaster via PDOK OGC API | `data/raw/bag_pand_raw.gpkg`, `data/processed/bag_pand_aoi.gpkg`, BAG attributes and geometry in `outputs/` and `qgis/` | [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/) (as declared by the PDOK API) | none required; given as good practice: "BAG © Kadaster" |
| **Metadata records** (NGR XML, PDOK WMS capabilities, PDOK API landing page) | `data/raw/metadata/` | as published by PDOK / Nationaal Georegister | stored unchanged for provenance |
| **Basemaps** in the interactive map (loaded online, not stored here) | `outputs/interactive/geochange_nl.html` | OpenStreetMap: [ODbL](https://opendatacommons.org/licenses/odbl/); BRT Achtergrondkaart (Kadaster via PDOK): CC BY 4.0 | "© OpenStreetMap contributors"; "Kadaster / PDOK" |

## 3. Model and derived segmentation results

| Component | Licence | Notes |
|---|---|---|
| **SAM 3** (`facebook/sam3`, Meta) | [SAM License](https://github.com/facebookresearch/sam3/blob/main/LICENSE), version of 19 November 2025 (custom; gated on Hugging Face) | **No model weights or SAM code are included.** The licence asks that published research results acknowledge the use of SAM 3, and it excludes military, warfare, nuclear and espionage uses and uses that breach trade controls or privacy law. It does not state whether model outputs count as derivative works. |
| **AI roof instances** (masks and polygons) | CC BY 4.0, as part of my results | Produced with SAM 3 on Beeldmateriaal imagery: `outputs/segmentation*/`, `outputs/geochange_segmentation_*.zip`. Reuse should credit "Beeldmateriaal.nl" and acknowledge SAM 3 (Meta). |
| **segment-geospatial** (SamGeo3) | MIT | used in Google Colab; not included |

## 4. Software used (not included)

Python, GDAL, rasterio, GeoPandas, Shapely, pyproj, NumPy, pandas, SciPy, Matplotlib, Pillow, Folium (MIT) and
Leaflet (BSD-2-Clause, loaded from a CDN by the interactive map), Jupyter, and QGIS (GPL, used only to build and
open the project file). All are open source under their own licences.

## 5. Independence

This is an independent, educational project. It was inspired by the Rijksvastgoedbedrijf's public use of AI on
aerial photos, but it is not an official Rijksvastgoedbedrijf, Kadaster or PDOK product, and it is not endorsed
by them. Use of their data does not imply endorsement.
