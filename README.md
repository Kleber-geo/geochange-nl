# GeoChange NL

AI-assisted building change detection and BAG data-quality assessment from Dutch aerial imagery.

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Docs & figures: CC BY 4.0](https://img.shields.io/badge/docs%20%26%20figures-CC%20BY%204.0-lightgrey.svg)](LICENSES.md)
![Python 3.11](https://img.shields.io/badge/python-3.11-informational.svg)

GeoChange NL is an independent GeoAI project by Kleber Pereira. It tests whether open aerial imagery, a
pretrained segmentation model and the Dutch building register (BAG) can together point a reviewer to buildings
that have changed, and to places where the register and the imagery disagree.

Nederlandstalige samenvatting: [docs/portfolio_samenvatting_nl.md](docs/portfolio_samenvatting_nl.md)

[![Project summary](docs/images/geochange_nl_summary.jpg)](outputs/figures/geochange_nl_summary.png)

## Summary

Building registers need to be current and complete. Checking new aerial photos against a register by hand is
slow, so in this project AI takes the first pass and a person makes the final
judgement.

For a 250 × 250 m residential area in Leidsche Rijn (Utrecht), I used SAM 3 to outline roofs in the 2022 and
2026 PDOK aerial images (8 cm). I matched the outlines between the two years and against BAG, ranked the
differences with explicit rules, and reviewed the most important cases myself.

Main findings:

- 15 of the 40 matched object groups show a candidate physical change between 2022 and 2026: the demolition of a
  2,457 m² building (also recorded in BAG as "Pand gesloopt"), new construction on several plots, completed roofs
  and two temporary site cabins.
- The register was largely up to date. The large changes were already in BAG, and most disagreements between
  imagery and register point to the model: 134 registered buildings had no AI outline (unverified omissions; 105
  of them smaller than 30 m²).
- I reviewed 18 of the 81 review items (17 distinct objects at 13 sites). My judgement agreed with the automated
  candidate in 13 cases, resolved 2 uncertain cases, added a second aspect in 2 and left 1 open. None contradicted
  it, and none of the reviewed AI outlines was a false detection.
- One object (P002) is visible in the imagery but not in BAG. Its function cannot be judged from above, so it
  needs another source.

The workflow separates physical change, construction progress, temporary structures and model errors, so that a
model error does not turn into a register change. It is a triage method. I do not claim an overall model
accuracy, because the reviewed items are a purposive selection.

## At a glance

| | |
|---|---|
| Study area | Leeuwesteyn, Leidsche Rijn, Utrecht; 250 × 250 m; EPSG:28992 (Amersfoort / RD New) |
| Data | PDOK aerial imagery 2022 and 2026 (8 cm RGB, © Beeldmateriaal.nl, CC BY 4.0); BAG building register (Kadaster, Public Domain Mark 1.0) |
| Model | SAM 3 (`facebook/sam3`, Meta) via segment-geospatial, text prompt "building roof"; no training; BAG never used as model input |
| Analyses | temporal change detection 2022 → 2026; many-to-many BAG comparison; prioritised review list |
| Outputs | Jupyter notebook, interactive web map, QGIS project with an editable validation layer, HTML review tool |
| Methods | PDOK WMS and OGC API Features; rasterio, GeoPandas, GDAL; SAM 3 on a cloud GPU; tolerance-based spatial matching; union-find grouping; cartography in Matplotlib, Folium and QGIS |

## Contents

1. [Workflow](#1-workflow)
2. [Key findings (automated)](#2-key-findings-automated)
3. [Human validation and case studies](#3-human-validation-and-case-studies)
4. [Explore the results](#4-explore-the-results)
5. [Reproduce the analysis](#5-reproduce-the-analysis)
6. [Limitations](#6-limitations)
7. [Operational relevance and next steps](#7-operational-relevance-and-next-steps)
8. [Repository structure](#8-repository-structure)
9. [Licences and attribution](#9-licences-and-attribution)
10. [AI-assisted development](#10-ai-assisted-development)

## 1. Workflow

```mermaid
flowchart LR
    subgraph Data["Open data (PDOK)"]
        A["Aerial imagery 2022 + 2026<br/>8 cm, tiled WMS download"]
        C["BAG pand<br/>OGC API, snapshot 2026-12-11"]
    end
    A --> B["Identical 16 cm grid<br/>for both years"]
    B --> E["SAM 3 in Google Colab<br/>prompt 'building roof'<br/>own tiling, scores kept"]
    E --> F["AI roof instances<br/>2022: 29 · 2026: 34"]
    F --> G["Temporal change<br/>2 m tolerance, n:m groups,<br/>image evidence"]
    F --> H["BAG comparison<br/>many-to-many,<br/>status kept separate"]
    C --> H
    G --> I["Change typology +<br/>prioritised review list<br/>(81 items, close-ups)"]
    H --> I
    I --> K["Human validation<br/>review tool / QGIS<br/>18 of 81 reviewed"]
    I --> L["Interactive map,<br/>QGIS project, figures"]
    K --> M["Comparison with the<br/>automated candidates,<br/>case studies"]
```

| Phase | What happens | Design choices |
|---|---|---|
| 1. Data and alignment | Download BAG and the 8 cm imagery (tiled: the WMS serves at most 2500 px per request); check the overlay. | Removed BAG statuses (gesloopt, niet gerealiseerd, ten onrechte opgevoerd) are filtered out but kept separately. |
| 2. Segmentation | SAM 3 through SamGeo3 on a Colab T4 GPU: 16 cm input, 1024 px tiles with ≥ 128 px overlap, confidence 0.5, minimum 3 m², duplicates removed at IoU 0.7. Identical settings for both years. | My own tiling loop keeps per-instance scores and removes duplicates between tile overlaps. The 2022 image is resampled onto the 2026 grid. |
| 2b. Registration check | Phase correlation between the years. | 2022 roofs lie 0.5–1.8 m further south (relief displacement, not a georeferencing error), so objects are matched with a tolerance, never pixel by pixel. |
| 3. Temporal change | Pair metrics (IoU, directional and tolerant coverage, distances, area); link if ≥ 50 % of either lies within 2 m; union-find groups (1:1 … n:m); shift-tolerant grey-value correlation as independent image evidence. | Five classes: unchanged, new, demolition, modification, uncertain. Tolerances of 1, 2 and 3 m tested; 2 m chosen. |
| 4. BAG comparison | Coverage of each BAG pand by the union of AI instances and vice versa, with and without tolerance; correspondence groups, spatial class, review categories, priority list. | Never 1:1 matching. BAG status kept apart from the spatial class. A missed building is "not detected (unverified)", never "demolished". |
| 5. Synthesis | Change typology, interactive map, validation workflow, summary figure. | No new analysis; earlier outputs are checksum-verified before and after. |
| 6. Human validation | My review export is verified, backed up, synchronised with the QGIS layer and compared with the automated candidates, per item, object and site. | My exported CSV is the read-only source of truth. Nothing is completed or corrected; inconsistencies are flagged for my attention. Counts, never accuracy. |

## 2. Key findings (automated)

Everything in this section is an automated candidate. The results of my manual review are in
[section 3](#3-human-validation-and-case-studies).

[![Aerial imagery 2022 and 2026](docs/images/aerial_2022_vs_2026.jpg)](outputs/figures/aerial_2022_vs_2026.png)

### Segmentation

The scores are the model's own confidences, not calibrated probabilities.

| Year | AI roof instances | Model score (min–max, mean) | Area |
|---|---:|---|---|
| 2022 | 29 | 0.513–0.829, mean 0.609 | mean 312 m² |
| 2026 | 34 | 0.502–0.787, mean 0.636 | median 182 m² |

### Temporal change, 2022 → 2026 (40 groups)

The Phase 3 classes are kept as they are; the interpretation domain below is derived from them by a fixed rule.
A footprint mutation is a change to a building's registered 2-D outline (new, demolished or extended);
"mutation" is the term used in Dutch register maintenance.

| Interpretation domain | Groups | Examples |
|---|---:|---|
| Physical change with footprint mutation | 9 | G1: demolition of a 2,457 m² building, supported by a BAG "Pand gesloopt" record. G5: a 33 m² removal on a redevelopment plot. G8, G23, G30: new buildings under construction ("Bouw gestart"), G8 being 572 m². G37, G12, G16, G39: new small structures (16–54 m²). |
| Physical change without footprint mutation | 4 | G17, G29, G36, G38: unfinished roofs in 2022, completed roofs with solar panels in 2026 (BAG in gebruik, bouwjaar 2023). |
| Temporary structure | 2 | G7, G18: site cabins on a construction site. |
| Uncertain | 6 | four small objects (about 16 m²); G4, a 99 m² structure at the edge without BAG pand; G19, a 38 m² object without BAG footprint. |
| Segmentation error | 6 | G2, G3, G6, G28: buildings missed by SAM 3 in one year (BAG confirms they stand). G11, G32: outline inconsistencies. |
| No change | 13 | |

[![Change map 2022–2026](docs/images/change_map_2022_2026.jpg)](outputs/figures/change_map_2022_2026.png)

### BAG comparison, 2026 (331 BAG pand)

| Category | BAG pand |
|---|---:|
| Good spatial correspondence | 117 |
| Partial correspondence / possible geometry discrepancy | 12 |
| Not detected by AI (AI omission, unverified) | 134 (105 of them < 30 m²: sheds and storage units) |
| Construction status / acquisition-date discrepancy ("Bouw gestart") | 66 |
| Not assessable (study-area edge) | 2 |

The 123 BAG–AI links form 30 correspondence groups, of which only 4 are 1:1: one AI roof instance covers on
average 3.6 BAG pand, and at most 10 (terraced rows). Of the 34 AI roof instances, 28 correspond with BAG, 3 are
construction inside a "Bouw gestart" footprint, 2 are site cabins and 1 (38 m²) has no BAG footprint. The review
list has 2 High, 39 Medium and 177 Low priority objects; together with the 40 change groups this gives 81 review
items (P001–P041, G1–G40).

Of the 136 in-use BAG pand of at least 30 m², 107 (79 %) have a matching AI roof instance. This is agreement
with the register, not model accuracy. Comparing 34 AI roof instances with 331 BAG pand does not measure accuracy
either: one roof instance covers a whole terraced row while BAG has one pand per dwelling; BAG includes sheds and
plots where construction has only just started; the register and the images have different dates; a roof in an
orthophoto is not a registered outline; and there is no independently validated reference set yet.

[![BAG correspondence map 2026](docs/images/bag_correspondence_map_2026.jpg)](outputs/figures/bag_correspondence_map_2026.png)

## 3. Human validation and case studies

I checked 18 of the 81 review items against the 2022 and 2026 imagery, the SAM 3 detections and BAG, in QGIS and
on the interactive map. I entered my judgements in the review tool and exported them to
`outputs/validation/human_validation_results.csv`. That file is the source of truth: the pipeline reads it, copies
it verbatim into the QGIS layer, and never completes or changes an entry.

[![Human validation overview](docs/images/human_validation_overview.jpg)](outputs/figures/human_validation_overview.png)

Review items are not independent findings, because several describe the same object or plot. I therefore count
each theme in three ways. Items are review records with my judgement. Objects merge items whose outlines overlap:
P001 is one pand inside the terraced row G2, so the 18 items describe 17 physical objects. Sites merge objects
that share a BAG pand or an AI roof instance, which gives 13 sites: G8, P008 and P009 are three structures on one
"Bouw gestart" pand; G5, G7 and G18 are a removed structure and two site cabins on one plot; P001 and G2 are one
terraced row.

Human-validated findings (`outputs/human_validation/summary_by_theme.csv`):

| Theme | Items | Objects | Sites | Review IDs |
|---|---:|---:|---:|---|
| Physical change: new building or extension | 11 | 11 | 9 | G8, G10, G12, G16, G37, G39, G40, P004, P006, P008, P009 |
| Physical change: demolition or removal | 2 | 2 | 2 | G1, G5 |
| Temporary structure (site cabins) | 2 | 2 | 1 | G7, G18 |
| AI omission: labelled "missed building" | 2 | 1 | 1 | P001, G2 (one terraced row) |
| AI omission: standing in 2026 without a 2026 AI instance | 4 | 3 | 3 | P001, G2, P004, P006 |
| False detection (commission) | 0 | 0 | 0 | none of the 12 reviewed items with a 2026 AI instance |
| Cannot determine from imagery | 1 | 1 | 1 | P002 |
| BAG consistent with the 2026 image | 14 | 13 | 11 | |
| BAG not applicable | 3 | 3 | 1 | G5, G7, G18 |
| Object visible but not in BAG | 1 | 1 | 1 | P002 |
| Register action: none | 17 | 16 | 12 | |
| Register action: check existence / registration | 1 | 1 | 1 | P002 |

My confidence was high for 6 items and medium for 12.

Compared per item with the automated candidates, 13 of my judgements agree, 2 resolve an "uncertain" group (G10,
G40), 2 record a different aspect (P004 and P006 are new buildings that SAM 3 also missed), 1 is left open (P002)
and none contradict the automated result. These counts are not an accuracy estimate. The review was not blind (I
could see the automated result and the AI assistant's preliminary notes), there was one reviewer, the selection
was purposive and the items overlap.

### Case studies

[![Case studies](docs/images/human_validation_case_studies.jpg)](outputs/figures/human_validation_case_studies.png)

1. G1, demolition. I confirmed the demolition with high confidence. BAG holds a "Pand gesloopt" record and 37 new
   "Bouw gestart" pand on the site.
2. G8 with P008 and P009, new construction on one "Bouw gestart" plot (three structures, one site). I judged BAG
   consistent: the Phase 4 label "construction status discrepancy" here means expected construction progress, not
   a register error.
3. P001 with G2, an AI omission. A High-priority candidate turned out to be a terraced row that SAM 3 found in
   2022 and missed in 2026. The rule that a missing detection is never a demolition held.
4. G10 and G40, an "uncertain" group resolved: small new buildings (about 16 m², BAG in gebruik since 2023).
5. P002, the one open case: an object without a BAG footprint whose function cannot be judged from aerial
   imagery. My action is "check existence / registration" via BGT, AHN or field observation; my note says "no
   confirmed BAG error".

The full texts are in notebook section 47 and `outputs/human_validation/case_studies.csv`.

### P001 threshold sensitivity

Phase 4 describes a non-detected BAG pand as "also detected in 2022" only if its 2022 AI coverage within 2 m is
at least 0.8. For P001 that coverage is 0.787, so the automated text reads "not detected in 2022 either",
although the pand lies inside the 2022 instance of group G2. My note is right; the automated text is kept as an
original result (`outputs/human_validation/p001_threshold_sensitivity.csv`).

With any threshold from 0.5 to 0.75, P001 would read "also detected in 2022", and the count of larger (≥ 30 m²)
misses that were detected in 2022 would be 13 instead of 12. P001 is the only pand of at least 30 m² with
coverage between 0.6 and 0.8. The priority is not affected, because the priority rule does not use this
coverage: P001 is High because it is ≥ 30 m², built in or before 2021, and its image similarity was low (r = 0.32
< 0.4). That proxy signalled change at a building that I judged to be standing in both years.

### Open points

These are listed in `outputs/human_validation/flags_for_reviewer.csv` for my own follow-up. None of them changed
an entry.

- The reviewer and date fields are empty.
- P001: the automated wording is a threshold artefact (see above).
- P002: "cannot determine" sits beside a note describing an object that is new since 2022; my note calls it
  rectangular, the AI assistant's preliminary note called it oval.
- G5: my note says there is no separate BAG footprint, while Phase 4 links the group to a "Bouw gestart" pand.
- Some unreviewed records share an AI instance with a reviewed item (P002 = G19, G8 = P007, P008 = G23,
  P009 = G30, plus the plot P003) or a BAG pand (the rest of P001's terraced row: G2 contains P014, P016, P034,
  P035, P037 and P038; G1 = P021). My judgements may carry over to them, but they are not copied.

## 4. Explore the results

### Interactive map

[![Interactive map preview](docs/images/interactive_map_preview.jpg)](outputs/interactive/geochange_nl.html)

`outputs/interactive/geochange_nl.html` (Folium/Leaflet) shows both image years, the AI roof instances, BAG by
status, the change groups, the BAG correspondence, the review candidates and my validation, with a popup for
every object. GitHub shows HTML files as source code, so download or clone the repository and open the map
locally, keeping the folder structure. I recommend Chrome, in which the map and its close-ups were tested. For
Safari, which needs a local web server, and for other browsers, see
[docs/interactive_map.md](docs/interactive_map.md).

### QGIS project

`GeoChange_NL.qgz` (QGIS 3.32 or later; relative paths, EPSG:28992) contains both image years at 16 cm and 8 cm,
the study area, BAG by status and by AI-correspondence category, the AI roof instances of both years, change
groups G1–G40 and an editable "Manual validation" layer.

- It has seven map themes (2026 imagery, 2022 imagery, temporal change, BAG comparison, … and "Human validation:
  reviewer's change type") and 81 bookmarks.
- Reviewed items are drawn in green with a tick after the ID; the style "By reviewer's change type" colours them
  like the overview figure.
- Items can be found by ID with the locator (`f P001`), the attribute table (Cmd/Ctrl+J zooms to the selection) or
  the bookmarks.
- QGIS opens only derived copies (`qgis/`) and the validation GeoPackage, never the analysis files.
- Step-by-step guide: [docs/qgis_validation_guide.md](docs/qgis_validation_guide.md).

### Validation tools

All 81 items are in review order (P001, P002, G1, the other change groups, then the Medium items P003–P041). Each
review ID is shown next to the BAG `identificatie`, AI instance or group ID. Three routes write the same CSV
format:

- the HTML review tool `outputs/validation/review_tool.html`, a single file with the close-ups embedded (tested in
  WebKit, the engine behind Safari); entries stay in the browser and are exported to CSV;
- QGIS: edit `outputs/validation/human_validation.gpkg` in the project (drop-down lists, close-up in the form);
  the layer action "Export validation to CSV" writes the review-tool format;
- a spreadsheet: `outputs/validation/validation_worksheet.csv`.

Automated and human fields are kept apart, and the human fields start empty. I made my 18 judgements in the
review tool; `qgis/sync_human_validation.py` copied them verbatim into the QGIS layer after making read-only
backups (kept locally). The sync refuses to overwrite values entered in QGIS.

## 5. Reproduce the analysis

### Local analysis (no GPU needed)

```bash
git clone <repository-url> geochange-nl && cd geochange-nl
conda env create -f environment.yml        # Python 3.11, GDAL 3.12, rasterio, GeoPandas, Folium, …
conda activate geochange-nl
jupyter lab geochange_nl.ipynb
```

- Phase 1 downloads the data. Re-running it re-downloads BAG and changes the snapshot date. Phases 2–6 are
  self-contained and read their inputs from disk, so they can be re-run separately.
- The repository includes the data as downloaded (`data/raw/`), so the notebook can be followed without
  downloading anything.
- The notebook in this repository is a light copy: figure outputs are JPEG previews and the inline map output is
  a link. Re-running recreates the full outputs; `python tools/make_github_notebook.py <full.ipynb> <light.ipynb>`
  makes the light copy again.
- After a new review-tool export, run `python qgis/sync_human_validation.py` first, then Phase 6.

### Segmentation (GPU, Google Colab)

1. Open `segmentation_colab.ipynb` in Colab with a T4 GPU and upload the 16 cm image(s).
2. The SAM 3 weights are gated on Hugging Face: request access to `facebook/sam3` and accept its licence, then
   store a read token as a Colab secret named `HF_TOKEN`. Tokens are never written into a notebook.
3. Download the results ZIP and extract it into `outputs/`. `segmentation_colab_2022_cells.py` contains the 2022
   run for an already open session. Package versions are in `requirements-colab.txt`.

### Integrity

The segmentation results are read-only and checksummed, and Phases 4–6 verify them (and all earlier outputs)
before and after they run:

```bash
cd outputs && shasum -a 256 -c segmentation_2026_baseline.sha256 segmentation_2022_results.sha256
```

### QGIS project

QGIS is only needed to use the project. To regenerate it (see section 6 of the QGIS guide), run
`qgis/build_qgis_data.py` and `qgis/create_human_validation_gpkg.py` in the conda environment, then
`qgis/build_qgis_project.py` with the Python that ships with QGIS. After saving the project in the QGIS GUI, run
`python qgis/strip_project_login.py GeoChange_NL.qgz` before committing, because QGIS stores the local login name
in the file.

## 6. Limitations

- There are no accuracy figures. All unreviewed classes are candidates, and 63 of the 81 items are unreviewed.
  The 18 validated items describe only themselves: a purposive, prioritised selection, judged by one reviewer
  (me) from imagery, without a field check and not blind to the automated result. An accuracy estimate needs a
  random, independently validated sample, ideally with two reviewers.
- Recall is incomplete. SAM 3 misses many small and shaded buildings and some clearly visible ones. Buildings
  missed in both years are invisible to the change detection, and the absence of a detection is not evidence
  that a building is absent.
- Instances are not buildings. Terraced rows merge into one roof instance, so single dwellings cannot be
  assessed, and some instances are fragmented or nested.
- Roof lean between the years (up to 1.8 m) and the difference between a visible roof and a registered outline
  are handled with a 2 m tolerance. Sixteen BAG pand change class between 1 m and 2 m; they are flagged.
- Only the national acquisition window (1 January – 1 June) is known for each image year; the exact flight dates
  are unknown. One BAG snapshot (December 2026) is compared with both years; no historical BAG versions were used.
- The image similarity is a proxy (shadows, season and solar panels affect it), and all thresholds were chosen on
  this single 250 × 250 m area. P001 shows how a wording threshold can mislead.
- The model scores are uncalibrated confidences, not probabilities.

## 7. Operational relevance and next steps

For GIS work, the project offers a reproducible path from automated candidates to a prioritised review with
before/after evidence. Judgements are stored under stable IDs with backups and a sync log, and can be made in
QGIS, a browser or a spreadsheet. It also handles details that real data require: many-to-many matching, a
tolerance for roof lean, and the difference between a visible roof and a registered outline.

For building register maintenance, the reviewed changes were mostly real and already in BAG. In an area with an
up-to-date register, the value lies less in finding register errors than in confirming that the register keeps
pace with the ground, in separating physical change from construction progress, temporary structures and model
errors, and in directing inspection time to the few objects that need another source, such as P002.

An organisation that maintains building information over a large area could use a pipeline like this for a
first pass over each new aerial-photo year, under four conditions: the AI is used for triage only (one of the two High-priority
items was a model error); the human step is part of the design; accuracy is measured on a random, independently
validated sample; and the organisation's own building records are added to PDOK and BAG.

Possible next steps:

1. Complete the 81-item review, then validate a stratified random sample (per category and size class) to
   estimate precision and recall.
2. Improve the instance definition: split roof instances along BAG pand boundaries after detection, test prompts
   such as "house" or "shed", or try a fine-tuned model.
3. Add height data (AHN lidar or stereo heights) to separate roofs from ground surfaces, measure roof lean and
   detect extra storeys.
4. Use per-image flight metadata where available, and historical BAG versions.
5. Scale up to larger areas on GPU infrastructure, with score calibration and performance monitoring per
   neighbourhood type.
6. Feed validated results back into the thresholds, and present candidates in existing GIS or register-maintenance
   tools with an audit trail of human decisions.

## 8. Repository structure

```
README.md, LICENSE, LICENSES.md   overview, MIT licence (my code), licence and attribution overview
licenses/                         verbatim licence texts: SAM License (Meta), CC BY 4.0
geochange_nl.ipynb                main notebook, Phases 1–6 (light copy: JPEG figure previews)
segmentation_colab.ipynb          Google Colab GPU notebook: SAM 3 segmentation
segmentation_colab_2022_cells.py  2022 run cells for an open Colab session
environment.yml                   local conda environment (analysis)
requirements-colab.txt            Colab packages (segmentation)
GeoChange_NL.qgz                  QGIS project (relative paths)
data/raw/                         downloads as received: 8 cm imagery 2022/2026, raw BAG, metadata records
data/processed/                   study area, filtered BAG, 16 cm images on one grid, input records
outputs/segmentation*/            SAM 3 results 2026 and 2022 (+ ZIPs, checksummed)
outputs/change_detection/         Phase 3: temporal change candidates, 27 close-ups
outputs/bag_comparison/           Phase 4: BAG comparison, priority list, 81 close-ups
outputs/synthesis/                Phase 5: change typology
outputs/interactive/              Phase 5: interactive map
outputs/validation/               review tool, worksheet, my review export (source of truth), QGIS validation layer, sync log
outputs/human_validation/         Phase 6: comparison, summaries, flags, P001 sensitivity, case studies
outputs/figures/                  full-resolution maps and figures
qgis/                             QGIS data copies, image VRTs, build / export / sync / login-strip scripts
tools/make_github_notebook.py     makes the light notebook copy
docs/interactive_map.md           opening the interactive map; browser notes
docs/qgis_validation_guide.md     step-by-step QGIS inspection and manual validation
docs/portfolio_samenvatting_nl.md Dutch summary
docs/images/                      web-sized figure copies for this README
```

## 9. Licences and attribution

I license only my own work. Third-party material keeps its own licence, and I grant no licence for model-derived
outputs whose status is uncertain.

| Part | Licence |
|---|---|
| My source code | [MIT](LICENSE) |
| My documentation, figure design and manual validation judgements | [CC BY 4.0](licenses/CC-BY-4.0.txt) (my own contribution only) |
| Aerial imagery (also inside figures, close-ups, map and review tool) | CC BY 4.0, attribution "Beeldmateriaal.nl"; changes: tiled download, clipping, resampling, re-encoding, overlays |
| BAG | Public Domain Mark 1.0 (Kadaster via PDOK) |
| SAM 3 | Meta's SAM License, copy in [licenses/SAM_LICENSE.txt](licenses/SAM_LICENSE.txt); no weights or SAM code included; this project acknowledges the use of SAM 3 |
| AI roof instances (SAM 3 outputs) and files that reproduce them | no licence granted by me; reuse follows the SAM License and the imagery attribution |
| Basemaps (online only) | © OpenStreetMap contributors (ODbL); BRT Achtergrondkaart, Kadaster via PDOK (CC BY 4.0) |

Two points remain open. The SAM License wording appears to support redistributing generated outputs, but it
does not explicitly define their classification or ownership; I publish the AI roof instances for transparency
and reproducibility, with a copy of the licence, and grant no licence of my own for them. The metadata records in
`data/raw/metadata/` are kept unchanged for provenance; their own redistribution licence has not been explicitly
confirmed. Sources, relevant licence provisions and file lists are in [LICENSES.md](LICENSES.md).

## 10. AI-assisted development

I developed the code, notebook structure and documentation with the help of an AI coding assistant (Claude,
Anthropic, via Claude Code). I set the objectives, design decisions and constraints, and I reviewed the results
and figures. All results were produced by executing the code locally or in Colab; nothing was fabricated. The
"preliminary visual interpretation" notes for 14 validation items were written by the AI assistant and are
labelled as such; they are not human validation. I did the manual validation of the 18 items myself. The AI
assistant verified, backed up, synchronised and summarised my judgements and flagged possible inconsistencies,
without changing or completing any entry.

Software: Python 3.11, GDAL 3.12, rasterio, GeoPandas, Shapely, pyproj, pyogrio, NumPy, pandas, SciPy,
Matplotlib, Folium/Leaflet, Jupyter and QGIS 3.32 (PyQGIS). SAM 3 (Meta, `facebook/sam3`) ran through
segment-geospatial 1.6.0 (SamGeo3, Qiusheng Wu) with sam3 0.1.4, PyTorch 2.14.1 and transformers 5.24.1 on a
Google Colab Tesla T4. Data: Beeldmateriaal Nederland and Kadaster, via PDOK.
