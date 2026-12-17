# Interactive map: opening it and browser notes

The interactive map `outputs/interactive/geochange_nl.html` is a single Folium/Leaflet page. It shows:

- the 16 cm aerial images of 2022 and 2026 (embedded) and the live PDOK aerial imagery;
- the AI roof instances of both years;
- BAG buildings by status, including removed records;
- the change groups G1–G40 and the BAG correspondence;
- the High and Medium review candidates;
- a "Human validation" layer, where the 18 items I reviewed are green with a tick (✓) and a popup that shows my
  judgement next to the automated result. Unreviewed items are grey and dashed.

AI omissions are drawn in neutral grey, because they are a model limitation, not a register error.

## Opening the map

GitHub shows HTML files as source code, so download or clone the repository and open the file locally. Keep the
folder structure: the popups load close-up images from `outputs/bag_comparison/closeups/`. The map needs an
internet connection for its JavaScript libraries and basemaps; the imagery of both years is embedded in the file.

The simplest route is to open the file in Chrome by double-clicking it.

## Browser support

What was tested is listed as tested; everything else is untested, not unsupported.

| Browser | Opening the file directly | Through a local web server |
|---|---|---|
| Chrome | map and popup close-ups work (tested) | works (tested) |
| Edge | not tested | not tested |
| Firefox | popup close-ups load (tested) | not tested |
| Safari | map works, popup close-ups do not load (tested) | not tested |

Safari does not let a local page read files in other folders, which is why the close-ups do not appear when the
file is opened directly. Serving the repository through a local web server avoids that restriction. From the
repository root:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/outputs/interactive/geochange_nl.html>.

The HTML review tool (`outputs/validation/review_tool.html`) has its close-ups embedded and does not have this
limitation. It was tested in WebKit, the engine behind Safari.
