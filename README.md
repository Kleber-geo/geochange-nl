# GeoChange NL

### AI-assisted building change detection and BAG data-quality assessment from Dutch aerial imagery

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Docs & figures: CC BY 4.0](https://img.shields.io/badge/docs%20%26%20figures-CC%20BY%204.0-lightgrey.svg)](LICENSES.md)
![Python 3.11](https://img.shields.io/badge/python-3.11-informational.svg)
![SAM 3](https://img.shields.io/badge/model-SAM%203-informational.svg)
![QGIS 3.32](https://img.shields.io/badge/QGIS-3.32-informational.svg)
![EPSG:28992](https://img.shields.io/badge/CRS-EPSG%3A28992-informational.svg)

**GeoChange NL** is an independent GeoAI portfolio project by Kleber Pereira. It shows how open aerial imagery, a
pretrained segmentation model and the Dutch building register can work together to keep building information
current, with a person making the final judgement.

**🇳🇱 Nederlandstalige samenvatting: [docs/portfolio_samenvatting_nl.md](docs/portfolio_samenvatting_nl.md)**

[![Project summary](docs/images/geochange_nl_summary.jpg)](outputs/figures/geochange_nl_summary.png)

## Executive summary

**The question.** Organisations that manage buildings and real estate need building information that is current,
complete and reliable. Comparing new aerial photos with a register by hand is slow. Can AI do the first pass and
point a reviewer to the places that matter?

**The approach.** For a 250 × 250 m residential area in Leidsche Rijn (Utrecht), SAM 3 outlined roofs in the 2022
and 2026 PDOK aerial images (8 cm). I matched the outlines between the years and against the national building
register (BAG), ranked the differences with transparent rules, and reviewed the most important ones myself.

**Main findings.**
- **15 of 40 matched object groups show a candidate physical change between 2022 and 2026**, including the
  demolition of a 2,457 m² building (also recorded in BAG as "Pand gesloopt"), new construction on several plots,
  completed roofs and two temporary site cabins.
- **The register was largely up to date.** The large changes were already in BAG. Most disagreements between the
  imagery and BAG point to the model rather than the register: 134 registered buildings had no AI outline
  (unverified omissions; 105 of them smaller than 30 m²).
- **81 items for review, 18 reviewed by me** (17 distinct objects at 13 sites). My judgements agreed with the
  automated candidate 13 times, resolved 2 uncertain cases, added a second aspect in 2 cases and left 1 open.
  None contradicted it, and none of the reviewed AI outlines was a false detection.
- **One object needs another source** (P002): visible in the imagery but not in BAG, and its function cannot be
  judged from above.

**Practical value.** The workflow separates real physical change, construction progress, temporary structures and
model errors, so that model errors never turn into register changes. It directs inspection time to the few objects
that need it and records every human judgement with an audit trail. It is a triage tool: **no overall model
accuracy is claimed**, because the reviewed items are a purposive selection.

## At a glance

| | |
|---|---|
| **Study area** | Leeuwesteyn, Leidsche Rijn, Utrecht · 250 × 250 m · EPSG:28992 (Amersfoort / RD New) |
| **Data** | PDOK aerial imagery 2022 and 2026 (8 cm RGB, © Beeldmateriaal.nl, CC BY 4.0) · BAG building register (Kadaster, Public Domain Mark 1.0) |
| **Model** | SAM 3 (`facebook/sam3`, Meta) via segment-geospatial, text prompt "building roof"; no training; BAG never used as input |
| **Analyses** | temporal change detection 2022 → 2026 · BAG comparison (many-to-many) · prioritised review list |
| **Outputs** | Jupyter notebook · interactive web map · QGIS project with an editable validation layer · HTML review tool |
| **Methods** | PDOK WMS and OGC API Features · rasterio, GeoPandas, GDAL · SAM 3 on a cloud GPU · tolerance-based spatial matching · union-find grouping · cartography in Matplotlib, Folium and QGIS |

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

---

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

| Phase | What happens | Key design choices |
|---|---|---|
| 1. Data and alignment | Download BAG and the 8 cm imagery (tiled: the WMS serves at most 2500 px per request); check the overlay. | Removed BAG statuses (gesloopt, niet gerealiseerd, ten onrechte opgevoerd) are filtered out but kept separately. |
| 2. Segmentation | SAM 3 through SamGeo3 on a Colab T4 GPU: 16 cm input, 1024 px tiles with ≥ 128 px overlap, confidence 0.5, minimum 3 m², duplicates removed at IoU 0.7. Identical settings for both years. | My own tiling loop keeps per-instance scores and removes duplicates between tile overlaps. The 2022 image is resampled onto the 2026 grid. |
| 2b. Registration check | Phase correlation between the years. | 2022 roofs lie 0.5–1.8 m further south (relief displacement, not a georeferencing error), so objects are matched with a tolerance, never pixel by pixel. |
| 3. Temporal change | Pair metrics (IoU, directional and tolerant coverage, distances, area); link if ≥ 50 % of either lies within 2 m; union-find groups (1:1 … n:m); shift-tolerant grey-value correlation as independent image evidence. | Five classes: unchanged, new, demolition, modification, uncertain. Tolerances of 1, 2 and 3 m tested; 2 m chosen. |
| 4. BAG comparison | Coverage of each BAG pand by the union of AI instances and vice versa, with and without tolerance; correspondence groups, spatial class, review categories, priority list. | Never 1:1 matching. BAG status kept apart from the spatial class. A missed building is "not detected (unverified)", never "demolished". |
| 5. Synthesis | Change typology, interactive map, validation workflow, summary figure. | No new analysis; earlier outputs are checksum-verified before and after. |
| 6. Human validation | My review export is verified, backed up, synchronised with the QGIS layer and compared with the automated candidates, per item, object and site. | My exported CSV is the read-only source of truth. Nothing is completed or corrected; inconsistencies are flagged for my attention. Counts, never accuracy. |

## 2. Key findings (automated)

Everything in this section is an **automated candidate**. Human-validated findings are in
[section 3](#3-human-validation-and-case-studies).

[![Aerial imagery 2022 and 2026](docs/images/aerial_2022_vs_2026.jpg)](outputs/figures/aerial_2022_vs_2026.png)

**Segmentation.** Scores are the model's own confidences, not calibrated probabilities.

| Year | AI roof instances | Model score (min–max, mean) | Area |
|---|---:|---|---|
| 2022 | 29 | 0.513–0.829, mean 0.609 | mean 312 m² |
| 2026 | 34 | 0.502–0.787, mean 0.636 | median 182 m² |

**Temporal change, 2022 → 2026 (40 groups).** The Phase 3 classes are kept as they are; the interpretation
domain is derived from them by a fixed rule. A *footprint mutation* is a change to a building's registered 2-D
outline (new, demolished or extended); *mutation* is the term used in Dutch register maintenance.

| Interpretation domain | Groups | Examples |
|---|---:|---|
| Physical change with footprint mutation | 9 | **G1:** demolition of a 2,457 m² building, supported by a BAG "Pand gesloopt" record. G5: a 33 m² removal on a redevelopment plot. G8, G23, G30: new buildings under construction ("Bouw gestart"), G8 being 572 m². G37, G12, G16, G39: new small structures (16–54 m²). |
| Physical change without footprint mutation | 4 | G17, G29, G36, G38: unfinished roofs in 2022, completed roofs with solar panels in 2026 (BAG in gebruik, bouwjaar 2023). |
| Temporary structure | 2 | G7, G18: site cabins on a construction site. |
| Uncertain | 6 | four small objects (about 16 m²); G4, a 99 m² structure at the edge without BAG pand; G19, a 38 m² object without BAG footprint. |
| Segmentation error | 6 | G2, G3, G6, G28: buildings missed by SAM 3 in one year (BAG confirms they stand). G11, G32: outline inconsistencies. |
| No change | 13 | |

[![Change map 2022–2026](docs/images/change_map_2022_2026.jpg)](outputs/figures/change_map_2022_2026.png)

**BAG comparison, 2026 (331 BAG pand).**

| Category | BAG pand |
|---|---:|
| Good spatial correspondence | 117 |
| Partial correspondence / possible geometry discrepancy | 12 |
| Not detected by AI (AI omission, unverified) | 134 (105 of them < 30 m²: sheds and storage units) |
| Construction status / acquisition-date discrepancy ("Bouw gestart") | 66 |
| Not assessable (study-area edge) | 2 |

- **Correspondence:** 123 BAG–AI links form 30 groups; only 4 are 1:1. One AI roof instance covers on average
  3.6 BAG pand, and at most 10 (terraced rows).
- **AI roof instances (34):** 28 correspond with BAG, 3 are construction inside a "Bouw gestart" footprint, 2 are
  site cabins, and 1 has no BAG footprint (38 m²).
- **Review list:** 2 High, 39 Medium and 177 Low priority objects; with the 40 change groups this gives
  **81 review items** (P001–P041, G1–G40).
- **Descriptive agreement:** 107 of the 136 in-use BAG pand of at least 30 m² (79 %) have a matching AI roof
  instance. This is agreement with the register, **not model accuracy**.

<details>
<summary><b>Why "34 detections vs. 331 BAG pand" is not an accuracy measure</b></summary>

- The units differ: one roof instance per terraced row, against one pand per dwelling.
- BAG contains sheds and plots where construction has only just started.
- The register and the images have different dates.
- A roof seen in an orthophoto is not a registered outline.
- No independently validated reference set exists yet.

</details>

[![BAG correspondence map 2026](docs/images/bag_correspondence_map_2026.jpg)](outputs/figures/bag_correspondence_map_2026.png)

## 3. Human validation and case studies

I checked **18 of the 81 review items** against the 2022 and 2026 imagery, the SAM 3 detections and BAG, in QGIS
and on the interactive map. I entered my judgements in the review tool and exported them to
`outputs/validation/human_validation_results.csv`. That file is the source of truth: the pipeline reads it, copies
it verbatim into the QGIS layer, and never completes or changes an entry.

[![Human validation overview](docs/images/human_validation_overview.jpg)](outputs/figures/human_validation_overview.png)

> [!IMPORTANT]
> **Review items are not independent findings.** Several items describe the same object or plot, so each theme is
> counted three ways:
> - **items:** review records with my judgement;
> - **objects:** items whose outlines overlap are merged. P001 is one pand inside the terraced row G2, so the 18
>   items describe **17 physical objects**;
> - **sites:** objects that share a BAG pand or an AI roof instance are merged, giving **13 sites**. G8, P008 and
>   P009 are three structures on one "Bouw gestart" pand; G5, G7 and G18 are a removed structure and two site
>   cabins on one plot; P001 and G2 are one terraced row.

**Human-validated findings** (`outputs/human_validation/summary_by_theme.csv`):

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

**Compared with the automated candidates** (per item): **13 agree**; **2 resolve an "uncertain" group** (G10,
G40); **2 record a different aspect** (P004 and P006 are new buildings that SAM 3 also missed); **1 is left open**
(P002); **none contradict** the automated result.

> [!CAUTION]
> The review was not blind: I could see the automated result and the AI assistant's preliminary notes. With one
> reviewer, a purposive selection and overlapping items, these counts are **not** an accuracy estimate.

### Case studies

[![Case studies](docs/images/human_validation_case_studies.jpg)](outputs/figures/human_validation_case_studies.png)

1. **G1, demolition.** I confirmed the demolition with high confidence. BAG holds a "Pand gesloopt" record and 37
   new "Bouw gestart" pand on the site.
2. **G8 (+ P008, P009), new construction on one "Bouw gestart" plot** (three structures, one site). I judged BAG
   consistent: the Phase 4 label "construction status discrepancy" here means expected construction progress, not
   a register error.
3. **P001 (+ G2), one AI omission.** A High-priority candidate turned out to be a terraced row that SAM 3 found in
   2022 and missed in 2026. The rule "a missing detection is never a demolition" held.
4. **G10 (and G40), an "uncertain" group resolved.** Small new buildings (about 16 m², BAG in gebruik since 2023).
5. **P002, the one open case.** An object without a BAG footprint whose function cannot be judged from aerial
   imagery. My action is *check existence / registration* via BGT, AHN or field observation; my note says "no
   confirmed BAG error".

Full texts: notebook section 47 and `outputs/human_validation/case_studies.csv`.

### P001 threshold sensitivity

Phase 4 describes a non-detected BAG pand as "also detected in 2022" only if its 2022 AI coverage within 2 m is at
least 0.8. For P001 that coverage is **0.787**, so the automated text reads "not detected in 2022 either", although
the pand lies inside the 2022 instance of group G2. My note is right; the automated text is kept as an original
result (`outputs/human_validation/p001_threshold_sensitivity.csv`).

- With any threshold from 0.5 to 0.75, P001 would read "also detected in 2022", and the count of larger (≥ 30 m²)
  misses that were detected in 2022 would be 13 instead of 12. P001 is the only pand ≥ 30 m² with coverage between
  0.6 and 0.8.
- The **priority is not affected**: the priority rule does not use this coverage. P001 is High because it is
  ≥ 30 m², built ≤ 2021, and the image similarity was low (r = 0.32 < 0.4). That proxy signalled change at a
  building that I judged to be standing in both years.

### Open points for my attention

Listed in `outputs/human_validation/flags_for_reviewer.csv`. They are kept open, and none of them changed an entry.

- The reviewer and date fields are empty.
- P001: the automated wording is a threshold artefact (above).
- P002: "cannot determine" sits beside a note describing an object that is new since 2022; my note calls it
  rectangular, the AI assistant's preliminary note called it oval.
- G5: my note says there is no separate BAG footprint, while Phase 4 links the group to a "Bouw gestart" pand.
- Overlapping records that are still unreviewed share an AI instance with a reviewed item (P002 = G19, G8 = P007,
  P008 = G23, P009 = G30, plus the plot P003) or a BAG pand (the rest of P001's terraced row: G2 contains P014,
  P016, P034, P035, P037 and P038; G1 = P021). My judgements may carry over, but they are not copied.

## 4. Explore the results

### Interactive map

[![Interactive map preview](docs/images/interactive_map_preview.jpg)](outputs/interactive/geochange_nl.html)

`outputs/interactive/geochange_nl.html` (Folium/Leaflet) shows both image years (embedded), the live PDOK imagery,
the AI roof instances, BAG by status, the change groups, the BAG correspondence, the review candidates and a
**Human validation** layer: the 18 items I reviewed are green with ✓ and a popup with my judgement next to the
automated result; unreviewed items are grey and dashed. Every object can be clicked. AI omissions are drawn in
neutral grey, because they are a model limitation, not a BAG error.

> [!TIP]
> GitHub shows HTML files as source code, so **download or clone the repository** and open the map locally. Keep
> the folder structure: the popups load close-ups from `outputs/bag_comparison/closeups/`. The map needs an
> internet connection for its JavaScript libraries and basemaps; the 16 cm imagery of both years is embedded.

| Browser | Open the file directly (double-click) | Through a local web server (recommended for Safari) |
|---|---|---|
| Chrome / Edge | ✅ map and popup close-ups (tested in Chrome) | ✅ (tested in Chrome) |
| Firefox | ✅ map and popup close-ups (close-up loading tested) | ✅ expected |
| Safari | ⚠️ map works, **popup close-ups do not load**: Safari blocks local pages from reading files in other folders | ✅ expected: use the server below |

To use a local web server, run this from the repository root and open
<http://localhost:8000/outputs/interactive/geochange_nl.html>:

```bash
python -m http.server 8000
```

### QGIS project

`GeoChange_NL.qgz` (QGIS 3.32 or later; relative paths, EPSG:28992) contains both image years at 16 cm and 8 cm,
the study area, BAG by status and by AI-correspondence category, the AI roof instances of both years, change
groups G1–G40 and an editable **Manual validation** layer.

- Seven map themes (2026 imagery, 2022 imagery, temporal change, BAG comparison, … and *Human validation:
  reviewer's change type*) and 81 bookmarks.
- Reviewed items are green and labelled ✓; the style *By reviewer's change type* colours them like the overview
  figure.
- Find items by ID with the locator (`f P001`), the attribute table (**Cmd/Ctrl+J** zooms to the selection) or the
  bookmarks.
- QGIS opens only derived copies (`qgis/`) and the validation GeoPackage, never the analysis files.
- Step-by-step guide: [`docs/qgis_validation_guide.md`](docs/qgis_validation_guide.md).

### Validation tools

All 81 items are in review order (P001, P002, G1, the other change groups, then the Medium items P003–P041). Each
**review ID** is shown next to the BAG `identificatie`, AI instance or group ID. Three equivalent routes write the
same CSV format:

- **HTML review tool** `outputs/validation/review_tool.html`: close-ups embedded, works in every browser
  (including Safari) and as a single file; entries stay in the browser and are exported to CSV.
- **QGIS:** edit `outputs/validation/human_validation.gpkg` in the project (Value Map drop-downs, close-up in the
  form); the layer action *Export validation to CSV* writes the review-tool format.
- **Spreadsheet:** `outputs/validation/validation_worksheet.csv`.

Automated and human fields are kept apart, and the human fields start empty. My 18 judgements were made in the
review tool and copied verbatim into the QGIS layer by `qgis/sync_human_validation.py`, after read-only backups
(kept locally). The sync refuses to overwrite values entered in QGIS.

## 5. Reproduce the analysis

**Local analysis (no GPU needed).**

```bash
git clone <repository-url> geochange-nl && cd geochange-nl
conda env create -f environment.yml        # Python 3.11, GDAL 3.12, rasterio, GeoPandas, Folium, …
conda activate geochange-nl
jupyter lab geochange_nl.ipynb
```

- **Phase 1 downloads the data.** Re-running it re-downloads BAG and changes the snapshot date. Phases 2–6 are
  self-contained and read their inputs from disk, so they can be re-run separately.
- The repository includes the data as downloaded (`data/raw/`), so the notebook can be followed without
  downloading anything.
- The notebook in this repository is a **light copy**: figure outputs are JPEG previews and the inline map output
  is a link. Re-running recreates the full outputs; `python tools/make_github_notebook.py <full.ipynb> <light.ipynb>`
  makes the light copy again.
- After a new review-tool export, run `python qgis/sync_human_validation.py` first, then Phase 6.

**Segmentation (GPU, Google Colab).**

1. Open `segmentation_colab.ipynb` in Colab with a T4 GPU and upload the 16 cm image(s).
2. SAM 3 weights are **gated** on Hugging Face: request access to `facebook/sam3` and accept its licence, then
   store a read token as a Colab **secret** named `HF_TOKEN`. Tokens are never written into a notebook.
3. Download the results ZIP and extract it into `outputs/`. `segmentation_colab_2022_cells.py` contains the 2022 run
   for an already open session. Package versions: `requirements-colab.txt`.

**Integrity.** The segmentation results are read-only and checksummed, and Phases 4–6 verify them (and all
earlier outputs) before and after they run:

```bash
cd outputs && shasum -a 256 -c segmentation_2026_baseline.sha256 segmentation_2022_results.sha256
```

**QGIS project.** QGIS is only needed to *use* the project. To regenerate it (see section 6 of the QGIS guide):
`qgis/build_qgis_data.py` and `qgis/create_human_validation_gpkg.py` in the conda environment, then
`qgis/build_qgis_project.py` with the Python that ships with QGIS. After saving the project in the QGIS GUI, run
`python qgis/strip_project_login.py GeoChange_NL.qgz` before committing: QGIS stores the local login name in the
file.

## 6. Limitations

- **No accuracy figures.** All unreviewed classes are candidates. The 18 validated items (17 objects at 13 sites)
  describe only themselves: a purposive, prioritised selection, one reviewer (me), not blind to the automated
  result, judging from imagery without a field check. An accuracy estimate needs a random, independently
  validated sample, ideally with two reviewers. **63 items are unreviewed.**
- **Incomplete recall.** SAM 3 misses many small and shaded buildings and some clearly visible ones. Buildings
  missed in both years are invisible to the change detection. Absence of a detection is not evidence of absence.
- **Instances are not buildings.** Terraced rows merge into one roof instance, so single dwellings cannot be
  assessed. Some instances are fragmented or nested.
- **Roof lean and roof vs. outline.** Roof lean between the years (up to 1.8 m) and the difference between a
  visible roof and a registered outline are handled with a 2 m tolerance. Sixteen BAG pand change class between
  1 m and 2 m; they are flagged.
- **Dates.** Only the national acquisition window (1 January – 1 June) is known for each image year; **the exact
  flight dates are unknown**. One BAG snapshot (December 2026) is compared with both years; no historical BAG
  versions were used.
- **Local thresholds.** The image similarity is a proxy (shadows, season and solar panels affect it), and all
  thresholds were chosen on this single 250 × 250 m area. P001 shows how a wording threshold can mislead.
- **Scores are not probabilities.** The model scores are uncalibrated confidences.

## 7. Operational relevance and next steps

- **For GIS professionals:** a reproducible pattern from automated candidates to a prioritised review with
  before/after evidence; structured judgements with stable IDs, backups and a sync log, usable in QGIS, a browser
  or a spreadsheet; and the details real data need: many-to-many matching, a roof-lean tolerance, and roof vs.
  registered outline.
- **For asset-information management:** in the reviewed items (17 objects at 13 sites) the changes were mostly
  real and **already in BAG**. The value lies in confirming that the register is in step with the ground; in
  separating physical change, construction progress, temporary structures and model errors, so that model errors
  never become register changes; and in directing inspection time to the few objects that need another source,
  such as P002.
- **For organisations managing large real-estate portfolios:** a pipeline like this could take the first pass over
  each new aerial-photo year, provided that the AI is used for
  triage (one of the two High-priority items was a model error), the human step is designed in, accuracy is
  measured on a random, independently validated sample, and the organisation's own asset registers are added to
  PDOK and BAG.

**Recommended next steps**

1. **Validate first:** complete the 81-item review (18 done), then validate a **stratified random sample** (per
   category and size class) to estimate precision and recall honestly.
2. **Better instance definition:** split roof instances along BAG pand boundaries only *after* detection, or test
   prompts such as "house" or "shed", or a fine-tuned model.
3. **Height data:** add AHN (lidar) or stereo heights to separate roofs from ground surfaces, measure roof lean and
   detect extra storeys.
4. **Exact dates:** use per-image flight metadata where available and historical BAG versions.
5. **Scale up:** larger areas on GPU infrastructure, score calibration, and performance monitoring per
   neighbourhood type.
6. **Integrate into a workflow:** feed validated results back into the thresholds and present candidates in
   existing GIS or asset-management tools, with an audit trail of human decisions.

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
docs/qgis_validation_guide.md     step-by-step QGIS inspection and manual validation
docs/portfolio_samenvatting_nl.md Dutch portfolio summary
docs/images/                      web-sized figure copies for this README
```

## 9. Licences and attribution

I license only my own work. Third-party material keeps its licence, and I grant no licence for model-derived
outputs whose status is uncertain.

| Part | Licence |
|---|---|
| My source code | [MIT](LICENSE) |
| My documentation, figure design and manual validation judgements | [CC BY 4.0](licenses/CC-BY-4.0.txt) (my own contribution only) |
| Aerial imagery (also inside figures, close-ups, map and review tool) | CC BY 4.0, attribution **"Beeldmateriaal.nl"**; changes: tiled download, clipping, resampling, re-encoding, overlays |
| BAG | Public Domain Mark 1.0 (Kadaster via PDOK) |
| SAM 3 | Meta's SAM License, copy in [`licenses/SAM_LICENSE.txt`](licenses/SAM_LICENSE.txt); **no weights or SAM code included**; this project acknowledges the use of SAM 3 |
| AI roof instances (SAM 3 outputs) and files that reproduce them | **no licence granted by me**: the SAM License does not define the status of model outputs; reuse follows the SAM License and the imagery attribution |
| Basemaps (online only) | © OpenStreetMap contributors (ODbL); BRT Achtergrondkaart, Kadaster via PDOK (CC BY 4.0) |

Details, file lists and the redistribution status of each part: [LICENSES.md](LICENSES.md).

## 10. AI-assisted development

- **Tools and data:** Python 3.11, GDAL 3.12, rasterio, GeoPandas, Shapely, pyproj, pyogrio, NumPy, pandas, SciPy,
  Matplotlib, Folium/Leaflet, Jupyter; QGIS 3.32 (PyQGIS). SAM 3 (Meta, `facebook/sam3`) through
  **segment-geospatial 1.6.0** (SamGeo3, Qiusheng Wu), with sam3 0.1.4, PyTorch 2.14.1 and transformers 5.24.1 on a
  Google Colab Tesla T4. Data: Beeldmateriaal Nederland and Kadaster, via PDOK.
- **AI assistance:** I developed the code, notebook structure and documentation with the help of an AI coding
  assistant (Claude, Anthropic, via Claude Code). I set the objectives, design decisions and constraints, and I
  reviewed the results.
  - All results were produced by executing the code locally or in Colab. Nothing was fabricated.
  - I reviewed the figures.
  - The "preliminary visual interpretation" notes for 14 validation items were written by the AI assistant and
    are labelled as such. They are not human validation.
  - I did the **manual validation** (18 items) myself. The AI assistant verified, backed up, synchronised and
    summarised my judgements, and flagged possible inconsistencies, without changing or completing any entry.

---

*Nederlandstalige samenvatting: [docs/portfolio_samenvatting_nl.md](docs/portfolio_samenvatting_nl.md).*
