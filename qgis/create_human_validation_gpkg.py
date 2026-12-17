"""Create the editable validation GeoPackage outputs/validation/human_validation.gpkg (layer `human_validation`).

Run from the project root in the conda environment of environment.yml (`geo` in the original run):
    python qgis/create_human_validation_gpkg.py

- One feature per review item (81): the same items, order and IDs as outputs/validation/validation_worksheet.csv
  and the HTML review tool (P001–P041, G1–G40).
- Geometry: the BAG pand, the 2026 AI roof instance or the Phase 3 change group the item refers to.
- Automated fields (prefix auto_ and the context fields) are copied from existing results; QGIS shows them read-only.
- The human fields are created EMPTY (NULL). Only the reviewer fills them, in QGIS.
- Safety: an existing file is never overwritten if any human field contains a value. An existing file without
  human entries is only replaced with --rebuild. The analytical datasets are opened read-only and checked unchanged.
"""
import hashlib
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'outputs/validation/human_validation.gpkg'
LAYER = 'human_validation'
BAG_GPKG = 'outputs/bag_comparison/bag_comparison_2026.gpkg'
CHG_GPKG = 'outputs/change_detection/change_candidates_2022_2026.gpkg'
WORKSHEET = 'outputs/validation/validation_worksheet.csv'
# Human fields, in form order. Their allowed values are configured in the QGIS project (build_qgis_project.py),
# with the same options as the HTML review tool.
HUMAN_FIELDS = ['validation_status', 'validated_change_type', 'validated_bag_assessment',
                'recommended_register_action', 'validation_confidence', 'validation_notes', 'reviewer',
                'validation_date']

if OUT.exists():
    old = pyogrio.read_dataframe(OUT, layer=LAYER, read_geometry=False)
    filled = old[[c for c in HUMAN_FIELDS if c in old.columns]].notna() & \
        (old[[c for c in HUMAN_FIELDS if c in old.columns]].astype(str).apply(lambda s: s.str.strip()) != '')
    if filled.any().any():
        sys.exit(f'{OUT} contains human validation entries ({int(filled.any(axis=1).sum())} items): NOT overwritten.')
    if '--rebuild' not in sys.argv:
        sys.exit(f'{OUT} already exists (no human entries). Use --rebuild to recreate it.')
    for s in ('', '-wal', '-shm'):
        Path(str(OUT) + s).unlink(missing_ok=True)

sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
SOURCES = [BAG_GPKG, CHG_GPKG, WORKSHEET]
before = {p: sha(p) for p in SOURCES}

read = lambda f, l: gpd.read_file(ROOT / f, layer=l)
bag = read(BAG_GPKG, 'bag_buildings')
ai26 = read(BAG_GPKG, 'ai_detections_2026')
p3 = read(BAG_GPKG, 'phase3_groups_bag')
groups = read(CHG_GPKG, 'change_groups')
det26 = read(CHG_GPKG, 'detections_2026')
ws = pd.read_csv(ROOT / WORKSHEET, dtype=str).fillna('')
assert len(ws) == 81 and ws.review_id.is_unique and ws['item'].is_unique

# Geometry and object identifiers per item (lookups only; no new analysis)
p3 = p3.set_index('group_id'); grp_geom = groups.set_index('group_id').geometry
g2022 = det26.set_index('instance_id').group_id
rows = []
for item in ws['item']:
    if item.startswith('G'):
        g = int(item[1:]); r = p3.loc[g]
        rows.append((grp_geom.loc[g], r.bag_ids or '', r.ids_2026 or '', r.ids_2022 or ''))
    elif item.startswith('AI'):
        a = ai26.set_index('ai_id').loc[int(item[2:])]
        rows.append((a.geometry, a.bag_ids or '', item[2:], p3.loc[g2022.loc[int(item[2:])]].ids_2022 or ''))
    else:
        b = bag.set_index('identificatie').loc[item]
        rows.append((b.geometry, item, b.ai_ids or '', ''))
geom, bag_ids, ai26_ids, ai22_ids = zip(*rows)

hv = gpd.GeoDataFrame({
    'review_id': ws.review_id,
    'review_order': ws.review_order.astype(int),
    'review_group': [p if p in ('High', 'Medium') else 'Change group' for p in ws.priority],
    'object_label': [f'Phase 3 change group {i}' if i.startswith('G') else f'AI roof instance 2026 #{i[2:]}'
                     if i.startswith('AI') else f'BAG pand {i}' for i in ws['item']],
    'item': ws['item'], 'item_type': ws.item_type,
    'priority': ws.priority.replace('', 'change group'),
    'priority_rank': pd.to_numeric(ws.priority_rank, errors='coerce').astype('Int64'),
    'bag_identificatie': bag_ids,          # BAG pand of the item, or linked to it (2 m tolerance)
    'ai_ids_2026': ai26_ids,               # AI roof instance(s) 2026 of the item, or linked to it
    'ai_ids_2022': ai22_ids,               # AI roof instance(s) 2022 in the same Phase 3 change group
    'auto_phase3_class': ws.auto_phase3_class, 'auto_change_type': ws.auto_change_type,
    'auto_interpretation_domain': ws.auto_interpretation_domain, 'auto_bag_category': ws.auto_bag_category,
    'auto_reason': ws.auto_reason, 'bag_context': ws.bag_context,
    'x_rd': ws.x_rd.astype(float), 'y_rd': ws.y_rd.astype(float),
    'closeup': ws.closeup,                 # relative to the project folder (where GeoChange_NL.qgz is)
    'preliminary_visual_interpretation': ws.preliminary_visual_interpretation,
    'preliminary_by': ws.preliminary_by, 'preliminary_date': ws.preliminary_date,
}, geometry=list(geom), crs=bag.crs)
for c in HUMAN_FIELDS:
    hv[c] = pd.Series([None] * len(hv), dtype='string')   # empty text fields (NULL)
assert hv.geometry.notna().all() and hv.is_valid.all() and hv.crs.to_epsg() == 28992
assert hv[HUMAN_FIELDS].isna().all().all()

hv.to_file(OUT, layer=LAYER, driver='GPKG', engine='pyogrio', dataset_options={'VERSION': '1.2'})
assert {p: sha(p) for p in SOURCES} == before, 'a source file changed'
chk = pyogrio.read_info(OUT, layer=LAYER)
types = dict(zip(chk['fields'], chk['dtypes']))
assert all(types[c] == 'object' for c in HUMAN_FIELDS), types
print(f'{OUT.relative_to(ROOT)}: {chk["features"]} items, human fields {HUMAN_FIELDS} empty; sources unchanged')
