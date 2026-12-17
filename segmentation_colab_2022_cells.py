# GeoChange NL: Step 12 (2022) cells for an ALREADY OPEN Colab session.
# Copy each block between "# %%" markers into a new code cell (Insert -> Code cell) at the end of your
# open notebook, and run them in order: 12a, 12b, 12c, 12d. Identical to Step 12 in segmentation_colab.ipynb.

# %%
# 12a: load the 2026 baseline settings, check the 2022 image, protect the outputs
import hashlib, json
from pathlib import Path
import rasterio
from google.colab import files

CONTENT = Path('/content')
FULL_TIF_2022 = CONTENT / 'aerial_2022_16cm.tif'
BASELINE_DIR = CONTENT / 'segmentation'              # 2026 results: never written by step 12
OUT_DIR_2022 = CONTENT / 'segmentation_2022'

# --- 1. Find the 2026 baseline metadata (still in this session, or uploaded) ---
candidates = [BASELINE_DIR / 'segmentation_metadata.json', CONTENT / 'segmentation_metadata.json']
if not FULL_TIF_2022.exists() or not any(p.exists() for p in candidates):
    print('Upload aerial_2022_16cm.tif (and, in a new session, the 2026 segmentation_metadata.json)')
    files.upload()
BASELINE_META = next(p for p in candidates if p.exists())
baseline = json.loads(BASELINE_META.read_text())
assert baseline['input_image']['file'] == 'aerial_2026_16cm.tif', 'this is not the 2026 baseline metadata'
print('2026 baseline settings read from', BASELINE_META)

# --- 2. Take every segmentation setting from the baseline ---
PROMPT = baseline['text_prompt']
BACKEND = baseline['model']['backend']
CONFIDENCE_THRESHOLD = baseline['model']['confidence_threshold']
mt = baseline['model']['mask_threshold']
MASK_THRESHOLD = mt if isinstance(mt, (int, float)) else 0.5   # meta backend: recorded as 'not used'; 0.5 was passed
TILE_SIZE = baseline['inference']['tile_size_px']
OVERLAP = baseline['inference']['min_overlap_px']
MIN_AREA_M2 = baseline['inference']['min_area_m2']
MIN_SIZE_PX = baseline['inference']['min_size_px']
NMS_IOU = baseline['inference']['duplicate_removal_iou']
RES = baseline['input_image']['processing_resolution_m']
SETTINGS_2022 = {'prompt': PROMPT, 'backend': BACKEND, 'confidence_threshold': CONFIDENCE_THRESHOLD,
                 'tile_size_px': TILE_SIZE, 'min_overlap_px': OVERLAP, 'min_area_m2': MIN_AREA_M2,
                 'min_size_px': MIN_SIZE_PX, 'duplicate_removal_iou': NMS_IOU, 'processing_resolution_m': RES}
print(json.dumps(SETTINGS_2022, indent=2))

# --- 3. The 2022 image must be on the 2026 processing grid ---
with rasterio.open(FULL_TIF_2022) as src:
    assert src.crs.to_epsg() == 28992, src.crs
    assert abs(src.res[0] - RES) < 1e-9 and src.shape == (1562, 1562), (src.res, src.shape)
    assert tuple(round(v, 3) for v in src.bounds) == (133500.0, 456000.0, 133750.0, 456250.0), src.bounds
SHA_2022 = hashlib.sha256(FULL_TIF_2022.read_bytes()).hexdigest()
print('2022 image OK:', FULL_TIF_2022.name, 'sha256', SHA_2022[:12], '…')

# --- 4. Protect the 2026 results: separate, empty output folder ---
assert OUT_DIR_2022.resolve() != BASELINE_DIR.resolve()
if OUT_DIR_2022.exists() and any(OUT_DIR_2022.iterdir()):
    raise RuntimeError(f'{OUT_DIR_2022} already contains results. Nothing was overwritten. '
                       'Download or rename that folder deliberately before running again.')
OUT_DIR_2022.mkdir(exist_ok=True)

# --- 5. Is the model from the 2026 run still loaded? ---
if 'sam' in globals() and 'segment_tile' in globals() and 'run_segmentation' in globals():
    loaded_conf = getattr(sam, 'confidence_threshold', CONFIDENCE_THRESHOLD)
    assert loaded_conf == CONFIDENCE_THRESHOLD, f'loaded model uses confidence {loaded_conf}; re-run step 7'
    print('SAM 3 is loaded in this session: reusing it. Continue with 12b.')
else:
    print('No model loaded (new session): run step 6 and step 7 now, then continue with 12b.')

# %%
# 12b: segment the 2022 image (same tiling, ownership and duplicate rules as 2026)
assert PROMPT == baseline['text_prompt'] and TILE_SIZE == baseline['inference']['tile_size_px'], 'settings changed: re-run 12a'
assert MODEL_INFO['model_id'] == baseline['model']['model_id'] and MODEL_INFO['backend'] == baseline['model']['backend']
gdf_2022, run_stats_2022 = run_segmentation(FULL_TIF_2022, '/content/tiles_full_2022', segment_tile)
print(gdf_2022['touches_tile_edge'].sum(), 'instances touch an inner tile edge')
gdf_2022.drop(columns='geometry').describe()[['score', 'area_m2']].round(2)

# %%
# 12c: export the 2022 results and metadata (only into segmentation_2022/)
targets = [OUT_DIR_2022 / f for f in ['building_instances_2022.tif', 'detected_buildings_2022.gpkg',
                                      'segmentation_preview_2022.png', 'segmentation_metadata_2022.json']]
assert not any(t.exists() for t in targets), '2022 results already exist: nothing was overwritten'
out_files_2022 = export_results(gdf_2022, FULL_TIF_2022, OUT_DIR_2022, '2022')

versions_now = {p: pkg_version(p) for p in baseline['package_versions']}
metadata_2022 = {
    'project': 'GeoChange NL', 'phase': 2, 'task': 'text-prompted building instance segmentation',
    'year': 2022, 'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    'model': MODEL_INFO, 'package_versions': versions_now,
    'package_versions_identical_to_baseline': versions_now == baseline['package_versions'],
    'gpu': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    'text_prompt': PROMPT, 'bag_used_as_prompt_or_input': False,
    'input_image': {'file': FULL_TIF_2022.name, 'sha256': SHA_2022, 'processing_resolution_m': RES,
                    'crs': 'EPSG:28992', 'grid': 'identical to aerial_2026_16cm.tif',
                    'source': 'PDOK Luchtfoto RGB 2022_orthoHR (8 cm), resampled (average) to ~16 cm'},
    'inference': {**baseline['inference']},
    'settings_from_baseline': SETTINGS_2022,
    'baseline_reference': {'file': 'segmentation/segmentation_metadata.json (2026)',
                           'sha256': hashlib.sha256(BASELINE_META.read_bytes()).hexdigest(),
                           'model_id': baseline['model']['model_id'], 'created_utc': baseline['created_utc']},
    'scores': 'per-instance confidence scores as returned by the model (column "score")',
    'results_full_area': {**run_stats_2022, 'files': out_files_2022},
}
with open(OUT_DIR_2022 / 'segmentation_metadata_2022.json', 'w') as f:
    json.dump(metadata_2022, f, indent=2, default=str)
if not metadata_2022['package_versions_identical_to_baseline']:
    print('NOTE: package versions differ from the 2026 run (recorded in the metadata):', versions_now)
print(json.dumps(metadata_2022['results_full_area'], indent=2, default=str))

# %%
# 12d: download ONLY the 2022 results as a ZIP
import shutil
zip_2022 = shutil.make_archive('/content/geochange_segmentation_2022', 'zip', root_dir='/content', base_dir='segmentation_2022')
print('ZIP contents:'); [print('  ', p.relative_to('/content')) for p in sorted(OUT_DIR_2022.rglob('*')) if p.is_file()]
files.download(zip_2022)
