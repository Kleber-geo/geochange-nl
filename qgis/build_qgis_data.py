"""Step 1 of 2 for the QGIS project: prepare the data the project reads.

Run from the project root in the conda environment of environment.yml (`geo` in the original run):
    python qgis/build_qgis_data.py

What it does (no new analysis, no segmentation):
- copies the existing result layers into qgis/geochange_nl_qgis.gpkg, joining attributes that already exist in
  other result files (change typology, Phase 3 image similarity, review IDs);
- writes small VRT files that point to the aerial images with relative paths;
- records the sha256 of every source file in qgis/qgis_data_sources.json.

Why copies? QGIS writes to every GeoPackage it opens (it switches the file to WAL mode, which changes its bytes),
and it may write .aux.xml statistics next to rasters. The original results in data/ and outputs/ must stay
byte-identical, so QGIS only ever opens the files in this folder. Source files are opened read-only here.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()
gdal.SetConfigOption('GDAL_PAM_ENABLED', 'NO')  # never write .aux.xml files next to the sources

ROOT = Path(__file__).resolve().parent.parent
QDIR = ROOT / 'qgis'
OUT = QDIR / 'geochange_nl_qgis.gpkg'

BAG_GPKG = 'outputs/bag_comparison/bag_comparison_2026.gpkg'
CHG_GPKG = 'outputs/change_detection/change_candidates_2022_2026.gpkg'
TYPOLOGY = 'outputs/synthesis/change_typology_2022_2026.csv'
IMAGES = {
    'aerial_2022_16cm': 'data/processed/aerial_2022_16cm.tif',
    'aerial_2026_16cm': 'data/processed/aerial_2026_16cm.tif',
    'aerial_2022_8cm': 'data/raw/aerial_2022_orthoHR.tif',
    'aerial_2026_8cm': 'data/raw/aerial_2026_orthoHR.tif',
}


def sha256(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def read(path, layer):
    return gpd.read_file(ROOT / path, layer=layer)


SOURCES = [BAG_GPKG, CHG_GPKG, TYPOLOGY, *IMAGES.values()]
before = {p: sha256(p) for p in SOURCES}

# --- 1. Layers copied as they are -----------------------------------------------------------------------------
study_area = read(BAG_GPKG, 'study_area')
bag = read(BAG_GPKG, 'bag_buildings')
removed = read(BAG_GPKG, 'bag_removed_records')
corr = read(BAG_GPKG, 'correspondence_groups')

# --- 2. AI roof instances of both years (SAM 3), with their Phase 3 change group -------------------------------
ai22 = read(CHG_GPKG, 'detections_2022')
ai26 = read(BAG_GPKG, 'ai_detections_2026')
d26 = read(CHG_GPKG, 'detections_2026').drop(columns='geometry')
ai26 = ai26.merge(d26[['instance_id', 'img_sim_to_2022', 'group_id', 'class_name']].rename(
    columns={'instance_id': 'ai_id', 'class_name': 'phase3_class_name'}), on='ai_id', how='left', validate='1:1')
assert len(ai26) == 34 and len(ai22) == 29
ai22['group_label'] = 'G' + ai22.group_id.astype(str)
ai26['group_label'] = 'G' + ai26.group_id.astype(str)

# --- 3. Temporal change groups with the Phase 5 change typology ----------------------------------------------
groups = read(CHG_GPKG, 'change_groups')
typ = pd.read_csv(ROOT / TYPOLOGY)
groups = groups.merge(typ[['group_id', 'change_type', 'interpretation_domain', 'physical_change', 'footprint_mutation',
                           'temporary', 'segmentation_error', 'bag_status_context', 'bag_temporal_interpretation']],
                      on='group_id', how='left', validate='1:1')
assert groups.interpretation_domain.notna().all() and len(groups) == 40
groups.insert(0, 'review_id', 'G' + groups.group_id.astype(str))
groups['closeup'] = [f'outputs/bag_comparison/closeups/G{g:02d}.png' for g in groups.group_id]

# --- 5. Write the QGIS GeoPackage (GeoPackage 1.2, readable by older QGIS/GDAL versions) ------------------------
if OUT.exists():
    OUT.unlink()
for p in [OUT.with_name(OUT.name + s) for s in ('-wal', '-shm')]:
    p.unlink(missing_ok=True)
layers = {
    'study_area': study_area,
    'change_groups_2022_2026': groups,
    'bag_buildings_2026': bag,
    'bag_removed_records': removed,
    'bag_ai_correspondence_groups': corr,
    'ai_roof_instances_2026': ai26,
    'ai_roof_instances_2022': ai22,
}
for i, (name, gdf) in enumerate(layers.items()):
    assert gdf.crs.to_epsg() == 28992, name
    opts = {'dataset_options': {'VERSION': '1.2'}} if i == 0 else {}
    gdf.to_file(OUT, layer=name, driver='GPKG', engine='pyogrio', **opts)
    print(f'{name:30s} {len(gdf):4d} features')

# --- 6. VRTs for the aerial images (relative paths; QGIS sidecar files then stay in qgis/) ---------------------
for name, src in IMAGES.items():
    vrt = QDIR / f'{name}.vrt'
    ds = gdal.Open(str(ROOT / src))  # read-only; PAM is disabled, so no .aux.xml is written next to the source
    stats = [ds.GetRasterBand(b).ComputeStatistics(False) for b in (1, 2, 3)]
    gdal.Translate(str(vrt), ds, format='VRT'); ds = None
    text = vrt.read_text()
    text = text.replace(f'relativeToVRT="0">{ROOT / src}<', f'relativeToVRT="1">../{src}<')
    # ComplexSource instead of SimpleSource: GDAL then computes statistics on the VRT itself instead of passing the
    # request on to the source GeoTIFF (which would make QGIS write .aux.xml files into data/)
    text = text.replace('<SimpleSource>', '<ComplexSource>').replace('</SimpleSource>', '</ComplexSource>')
    # The band statistics computed above are copied into the VRT by gdal.Translate, so QGIS needs not compute them
    assert text.count('STATISTICS_MEAN') == 3, vrt
    assert f'relativeToVRT="1">../{src}<' in text and str(ROOT) not in text, f'VRT path not relative: {vrt}'
    vrt.write_text(text)
    print(f'{vrt.name:30s} -> ../{src}')

after = {p: sha256(p) for p in SOURCES}
assert after == before, 'a source file changed'
(QDIR / 'qgis_data_sources.json').write_text(json.dumps({
    'created': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    'note': 'Derived copy for QGIS only. Sources were read, never modified. Regenerate with qgis/build_qgis_data.py.',
    'geopackage': OUT.name, 'layers': {k: len(v) for k, v in layers.items()},
    'images': {k: f'{k}.vrt -> ../{v}' for k, v in IMAGES.items()},
    'source_sha256': before,
}, indent=2, ensure_ascii=False))
print('sources unchanged; wrote', OUT.relative_to(ROOT))
