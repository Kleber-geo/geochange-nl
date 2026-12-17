# GeoChange NL in QGIS: inspecting candidates and manual validation

This guide explains how to open the QGIS project `GeoChange_NL.qgz`, find a review item (P001–P041, G1–G40),
compare the 2022 and 2026 images and record your judgement in QGIS. It was written for QGIS 3.32 (the version
installed on the development Mac). Later 3.x versions work the same way.

**Separation of results.**
- The automated results (prefix `auto_`, priority, IDs) are read-only in QGIS.
- Only the eight human fields are editable, and they are all empty at the start.
- The preliminary notes by the AI assistant are context. They are not a validation.
- The original analysis files in `data/` and `outputs/` are never opened by the project. QGIS reads copies in
  `qgis/` and the one editable file `outputs/validation/human_validation.gpkg`.

## 1. Open the project

1. Keep the folder structure intact. The project uses relative paths, so the whole `GeoChange NL` folder can be
   moved or copied, but `GeoChange_NL.qgz`, `qgis/`, `data/`, `outputs/validation/` and
   `outputs/bag_comparison/closeups/` must stay together.
2. Double-click `GeoChange_NL.qgz`, or use **Project ▸ Open…** in QGIS.
3. The map opens on the study area (Leeuwesteyn, 250 × 250 m) in EPSG:28992 (RD New), using map theme
   **1 Validation on 2026 imagery**. All data are local, so no internet is needed.

**Layers panel (top to bottom):**

| Group | Layers |
|---|---|
| Manual validation (editable) | **Manual validation – 81 review items**: the layer you edit |
| Temporal change 2022 → 2026 | change groups G1–G40, coloured by interpretation domain (hatched = uncertain or segmentation error) |
| BAG comparison 2026 | BAG pand by AI correspondence category (grey = AI omission, unverified); AI roof instances by BAG category; BAG–AI correspondence groups |
| BAG register (snapshot Dec 2026) | BAG pand by status (yellow = in gebruik, magenta dashed = Bouw gestart); removed records (red dotted) |
| AI roof instances (SAM 3) | 2026 (white) and 2022 (orange dashed) |
| Study area | 250 × 250 m frame |
| Aerial imagery | 2026 and 2022 at 16 cm (the analysis grid); 2026 and 2022 at 8 cm (the original downloads, switched off) |

The outline colours match the close-up images: yellow BAG in gebruik, magenta Bouw gestart, red removed, white
AI detection.

## 2. Find a review item by its ID

Use any of these four routes.

- **Locator bar** (bottom left, or **Cmd+K**):
  1. Select the layer *Manual validation* in the Layers panel.
  2. Type `f P001` (the `f` prefix searches features in the active layer) and press Enter. QGIS zooms to
     the item.
  3. `af G12` searches all layers.
- **Attribute table:**
  1. Right-click *Manual validation* ▸ **Open Attribute Table** (or press **F6**). The rows are sorted in
     review order: P001, P002, G1, …
  2. Click a row number to select it.
  3. Press **Cmd+J** (*Zoom map to selected rows*) or **Cmd+P** (*Pan map to selected rows*).
  4. To filter: the *Show All Features* drop-down ▸ **Field Filter ▸ Review ID**, then type `P0` or `G3`.
- **Spatial bookmarks:**
  1. Open **View ▸ Panels ▸ Spatial Bookmark Manager**, then **Project Bookmarks**.
  2. There are 81 bookmarks in three groups: *1 High priority*, *2 Change groups*, *3 Medium priority*.
  3. Double-click a bookmark to zoom to it.
- **On the map:** each item is labelled with its review ID. Hover the mouse with **View ▸ Show Map Tips** on
  to see its status and category.

## 3. Compare 2022 and 2026

- **Map themes.** Click the eye icon at the top of the Layers panel ▸ **Map Themes**:
  - *1 Validation on 2026 imagery*
  - *2 Validation on 2022 imagery*
  - *3 Temporal change detection 2022 → 2026* (change groups plus AI roof instances of both years)
  - *4 BAG comparison 2026*
  - *5 BAG status and AI 2026 on 2026 imagery*
  - *6 BAG status and AI 2022 on 2022 imagery*
  - *7 Human validation: reviewer's change type on 2026 imagery*. Reviewed items are coloured by your change type
    (orange = new building, aqua = temporary, violet = demolition, hatched grey = AI omission or cannot
    determine); unreviewed items are dashed.
- **Quick blink.** In theme 1, the 2022 image lies directly beneath the 2026 image. Untick and tick
  *Aerial 2026 – 16 cm* to flick between the years at the same zoom.
- **Full detail.** Tick the *8 cm original* layers for the native resolution.
- **Close-up.** The validation form (step 4) shows the close-up: 2022 on the left, 2026 on the right, with the
  AI detections, BAG outlines and the object under review in cyan. The action **Open close-up image (2022 |
  2026)** (right-click ▸ Actions, or the Actions tool) opens it full size.
- **Keep in mind:**
  - **Roof lean.** Roofs in 2022 lie 0.5–1.8 m further south than in 2026 (relief displacement), so a small
    shift is not a change.
  - **Dates.** Only the acquisition windows are known (1 January – 1 June of each year).
  - **BAG snapshot.** The same December 2026 BAG snapshot is drawn over both years.
- **Optional.** A swipe tool (for example the *MapSwipe Tool* plugin) makes the comparison easier, but it is
  not installed and not needed.

## 4. Record your judgement

1. Select *Manual validation* and click **Toggle Editing** (the pencil icon).
2. Open the form of an item in one of two ways:
   - use the **Identify Features** tool on the map (with *Auto open form* on), or
   - switch the attribute table to **Form View** (the icon at the bottom right of the attribute table).
3. **Tab "Validate":**
   - *Item (automated, read-only)*: review ID, object, priority and automated categories.
   - *Close-up* and the *preliminary note by the AI assistant (not a validation)*.
   - *Your judgement (human fields)*: fill these in.

   | Field | How to fill it |
   |---|---|
   | Validation status | `in progress`, `reviewed` or `needs second opinion`. Empty means not yet reviewed. |
   | Validated change type | the physical reality between 2022 and 2026 (same list as the HTML review tool) |
   | Validated BAG assessment | whether the BAG snapshot is consistent with the 2026 image |
   | Recommended register action | none / check status / check geometry / check existence / field visit |
   | Confidence | high / medium / low |
   | Notes | free text |
   | Reviewer | your name or initials |
   | Validation date | calendar picker (stored as `YYYY-MM-DD`) |

4. **Tab "Automated result and identifiers"** shows every automated field read-only: the Phase 3 class,
   change type, BAG category and reason, the linked BAG identificatie(s), the AI instance IDs of both years,
   and the RD coordinates.
5. Click **Save Layer Edits** (the disk icon next to the pencil) regularly, and always before you export.
   Only saved values are in the GeoPackage.

**Map styling by status:**
- dashed cyan = not yet reviewed
- amber = in progress
- green with a light fill = reviewed (✓ after the ID). This includes items that have a judgement but no status,
  such as the entries copied in from the HTML review tool (section 5a).
- purple = needs second opinion

Some review items have exactly the same geometry because they are the same object: P002 = G19, P008 = G23,
P009 = G30 and P007 ≈ G8. Where one of them is reviewed, its fill also shows under the other's label. The ✓ after
the ID tells which item is reviewed.

In the attribute table, reviewed rows are green and rows in progress or needing a second opinion are amber. To
see priority instead: right-click the layer ▸ **Styles ▸ By priority (High / Medium / change group)** (High =
red, Medium = amber, change group = cyan dashed). The style **By reviewer's change type** is the one used in theme 7.

## 5. Export to the review-tool CSV

- **In QGIS:**
  1. Open the attribute table of *Manual validation*.
  2. Open the **Actions** drop-down in the toolbar ▸ **Export validation to CSV (review-tool format)**.
  3. QGIS asks before it overwrites an existing file, and refuses if there are unsaved edits.
- **Without QGIS:** from the project root, any Python 3:
  `python qgis/export_human_validation.py`. Add `--overwrite` to replace an existing CSV.

The output is `outputs/validation/human_validation_results.csv`, with exactly the columns of the HTML review
tool's *Export CSV*: `review_order, review_id, item, item_type, human_change_type, human_bag_assessment,
human_register_action, human_confidence, human_notes, reviewer, review_date`. It contains all 81 rows, with
every value quoted. `validation_status` is not part of that structure and stays in the GeoPackage. Section 37
of `geochange_nl.ipynb` reads this CSV and reports counts only, never accuracy.

**Use one route per review round:** QGIS *or* the HTML review tool. Both export to the same file name.

## 5a. Judgements made in the HTML review tool

If you review in `review_tool.html` instead of in QGIS, bring the export into the QGIS layer with:

```bash
python qgis/sync_human_validation.py --check   # report only
python qgis/sync_human_validation.py           # copy
```

- **Source.** The CSV `outputs/validation/human_validation_results.csv` is the source; it is never changed.
- **Backups.** Before writing, the script saves a read-only copy of the CSV (named after its checksum) and a copy
  of the GeoPackage in `outputs/validation/backups/`.
- **What is copied.** The seven fields are copied verbatim, matched by review ID. An empty cell stays empty, and
  `validation_status` is not set.
- **Safety.** The script stops without writing if the GeoPackage already holds a *different* value for any
  item, so nothing typed in QGIS is overwritten. Every run is logged in `outputs/validation/sync_log.json`.
- **QGIS open.** If QGIS has the project open, reload the layer afterwards: right-click ▸ **Reload**, or reopen
  the project.

The 18 items of the first review round were brought in this way (sync of 2026-12-14; the review dates themselves were not entered). Afterwards a QGIS export reproduces the review-tool
CSV byte for byte (this was tested on a copy).

## 6. Good practice and safety

- Back up `outputs/validation/human_validation.gpkg` after each session, for example by copying it with the
  date in the file name.
- While QGIS has the file open you will see `human_validation.gpkg-wal` and `-shm` next to it. These are
  SQLite working files; QGIS merges them when you close the project.
- All other layers are set read-only in the project. Don't edit the files in `qgis/`. They are derived copies
  and are regenerated by the build scripts.
- **Regenerating the QGIS files** (only needed if earlier results change), from the project root:
  1. conda-environment python (`geo` in the original run): `qgis/build_qgis_data.py`. This creates the copies and the image VRTs, and checks that its
     source files are unchanged.
  2. conda-environment python: `qgis/create_human_validation_gpkg.py`. It refuses to overwrite a GeoPackage that contains
     any human entry, and needs `--rebuild` to replace an empty one.
  3. QGIS python: `qgis/build_qgis_project.py`. The command is in the file header. It reads the drop-down
     options from `outputs/validation/review_tool.html`, so both tools always offer the same values. It also
     blanks the login name that QGIS stores in the project file (see the next point).
- **Before publishing or committing the project file:** every save in the QGIS GUI writes your operating-system
  login name into `GeoChange_NL.qgz` (attribute `saveUser`). Remove it with
  `python qgis/strip_project_login.py GeoChange_NL.qgz` (standard library only). The author name in the
  project metadata is kept.
- No accuracy can be derived from the 81 items alone: they are a purposive, prioritised selection, not a random
  sample.
