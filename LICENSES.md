# Licences and attribution

This repository combines my own work with third-party data and with results produced by a third-party model.
I license only my own original work. Third-party material keeps its own licence, and I grant no licence for
model-derived outputs.

*This is a good-faith summary, not legal advice. Where it differs from a licence text, the licence text applies.
Sources were consulted on 17 December 2026 (section 6).*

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

| Source | Where | Licence | Attribution and notes |
|---|---|---|---|
| PDOK Luchtfoto RGB, Beeldmateriaal Nederland, 2022 and 2026 8 cm orthophotos | `data/raw/aerial_*_orthoHR.tif`, `data/processed/aerial_*_16cm*.tif`, `outputs/interactive/*.webp`, and as image content in figures, close-ups, previews, the map and the review tool | CC BY 4.0 | Attribution "Beeldmateriaal.nl". Changes made: assembled from WMS tiles and stored as GeoTIFF, clipped to the study area, resampled to 16 cm, cropped into close-ups, re-encoded as WebP (in Web Mercator for the map), and shown with overlays. |
| BAG (Basisregistratie Adressen en Gebouwen), Kadaster via PDOK OGC API | `data/raw/bag_pand_raw.gpkg`, `data/processed/bag_pand_aoi.gpkg`, BAG attributes and outlines in `outputs/` and `qgis/` | Public Domain Mark 1.0 | No attribution required; given as good practice: "BAG: Kadaster / PDOK". Filtered by status and clipped to the study area. |
| Metadata records: NGR ISO 19139 records of both image years, PDOK WMS capabilities, PDOK BAG API landing page | `data/raw/metadata/` | not stated for the records themselves | Stored unchanged as a record of what the services stated at download time; no licence granted by me. |
| Basemaps (loaded online by the map, not stored here) | `outputs/interactive/geochange_nl.html` | OpenStreetMap: ODbL; BRT Achtergrondkaart (Kadaster via PDOK): CC BY 4.0 | "© OpenStreetMap contributors"; "Kadaster / PDOK" |

Evidence for the imagery licence:

- PDOK describes the Luchtfoto RGB service as "voor iedereen kosteloos en vrij beschikbaar voor alle toepassingen
  … onder een CC-BY licentie" (free of charge and freely available to everyone for all applications, under a
  CC BY licence).
- Beeldmateriaal Nederland: "De beelden worden beschikbaar gesteld met een CC BY 4.0 licentie", and "Wel vragen
  wij voor publicaties te refereren aan beeldmateriaal.nl".
- The stored NGR records (2022: `cd9b7810-054e-4c8a-94dc-c9cf35a30f1d`, title "Luchtfoto Beeldmateriaal 2022
  7,5cm RGB open data"; 2026: `4d8e14a9-302c-48e7-a0ee-1b23ed2a2122`) state "Geen beperkingen", "Naamsvermelding
  verplicht, Beeldmateriaal.nl", "Er zijn geen condities voor toegang en gebruik" and link to CC BY 4.0. PDOK
  names the NGR record as the authoritative licence statement for each dataset ("Deze omschrijving is daarom
  leidend").

Evidence for BAG: the PDOK BAG API landing page (stored in `data/raw/metadata/pdok_bag_ogc_landing.json`) links
to "Public Domain Mark 1.0", and Kadaster describes BAG as open data under that mark.

Metadata records: PDOK states that almost all of its files and data services are available under an open licence
named in the metadata, and the WMS capabilities declare `Fees: None` and `AccessConstraints: None`. No source
states a licence for the metadata documents themselves.

Use of these data does not imply endorsement by Beeldmateriaal Nederland, Kadaster or PDOK.

## 3. SAM 3 and model-derived outputs (category D)

SAM 3 (`facebook/sam3`, Meta) is licensed under the SAM License, version of 19 November 2025. A verbatim copy
is in [licenses/SAM_LICENSE.txt](licenses/SAM_LICENSE.txt). No model weights or SAM code are included in this
repository; segment-geospatial (SamGeo3, MIT), used in Google Colab, is not included either.

Model-derived outputs are the AI roof instances (masks and polygons) produced with SAM 3 and everything that
reproduces their geometry:

- `outputs/segmentation/`, `outputs/segmentation_2022/`, `outputs/geochange_segmentation_2026.zip`,
  `outputs/geochange_segmentation_2022.zip`;
- the GeoPackages and geometry-bearing tables in `outputs/change_detection/`, `outputs/bag_comparison/`,
  `outputs/validation/human_validation.gpkg` and `qgis/geochange_nl_qgis.gpkg`;
- the AI outlines drawn in figures, close-ups, the map and the review tool.

Relevant provisions of the SAM License:

- Definition: "'SAM Materials' means, collectively, Documentation and the models, software and algorithms,
  including machine-learning model code, trained model weights, inference-enabling code, …".
- §1.b.i: "If you distribute or make the SAM Materials, or any derivative works thereof, available to a third
  party, you may only do so under the terms of this Agreement and you shall provide a copy of this Agreement with
  any such SAM Materials."
- §1.b.ii: "If you submit for publication the results of research you perform on, using, or otherwise in
  connection with SAM Materials, you must acknowledge the use of SAM Materials in your publication."
- §3 refers to "THE SAM MATERIALS AND ANY OUTPUT AND RESULTS THEREFROM", and §5.b to "the SAM Materials, outputs
  or results".
- §1.b.v excludes uses related to military or warfare purposes, nuclear industries or applications, espionage,
  and guns or illegal weapons, and uses prohibited by trade controls.

How this repository handles them: the licence copy is included, this project acknowledges the use of SAM 3
(Meta), and the outputs are published for transparency and reproducibility. The definition of SAM Materials does
not list outputs, and the licence mentions outputs separately from the SAM Materials, so its wording appears to
support redistributing them; the distribution terms of §1.b.i are also followed. The licence does not, however,
explicitly define whether generated outputs are SAM Materials or derivative works, or who owns them, and I found
no official Meta guidance on this. I therefore grant no licence of my own for the outputs. Anyone reusing them
should follow the SAM License, credit the imagery ("Beeldmateriaal.nl") and acknowledge SAM 3.

## 4. Software used (not included)

Python, GDAL, rasterio, GeoPandas, Shapely, pyproj, NumPy, pandas, SciPy, Matplotlib, Pillow, Folium (MIT),
Leaflet (BSD-2-Clause) and other Leaflet plug-ins loaded from CDNs by the interactive map, Jupyter, and QGIS
(GPL; used to build and open the project file). All are open source under their own licences.

## 5. Status

| Status | Point |
|---|---|
| Confirmed | Aerial imagery 2022 and 2026: CC BY 4.0, attribution "Beeldmateriaal.nl" (PDOK, Beeldmateriaal Nederland and the NGR records). |
| Confirmed | BAG: Public Domain Mark 1.0 (PDOK API, Kadaster). |
| Confirmed | My code (MIT) and my documentation, figure design and judgements (CC BY 4.0). |
| Confirmed | No SAM 3 weights or code are included; SAM 3 is acknowledged; a copy of the SAM License is included. |
| Interpretation | The SAM License wording appears to support redistributing generated outputs with a copy of the licence. |
| Interpretation | The metadata records are freely published service documents of open datasets; republishing unchanged copies is consistent with PDOK's open-data policy. |
| Open | The classification (SAM Materials, derivative work or neither) and the ownership of SAM 3 outputs are not defined in the licence. |
| Open | The redistribution licence of the metadata records themselves has not been explicitly confirmed. |

## 6. Sources

- SAM License: <https://github.com/facebookresearch/sam3/blob/main/LICENSE> (identical to
  <https://huggingface.co/facebook/sam3/blob/main/LICENSE>); model card <https://huggingface.co/facebook/sam3>
- PDOK Luchtfoto RGB (Open): <https://www.pdok.nl/introductie/-/article/pdok-luchtfoto-rgb-open->
- PDOK copyright and open data: <https://www.pdok.nl/copyright>, <https://www.pdok.nl/open-data>
- Beeldmateriaal Nederland: <https://www.beeldmateriaal.nl/dataroom>,
  <https://www.beeldmateriaal.nl/veelgestelde-vragen>
- BAG: <https://api.pdok.nl/kadaster/bag/ogc/v2?f=json>, <https://www.kadaster.nl/bag>
- Licence texts: <https://creativecommons.org/licenses/by/4.0/>,
  <https://creativecommons.org/publicdomain/mark/1.0/>
