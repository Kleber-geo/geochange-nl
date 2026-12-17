"""Copy the human judgements from the review-tool CSV into the QGIS validation layer (one direction only).

Source (authoritative): outputs/validation/human_validation_results.csv  (Export CSV of review_tool.html)
Target:                 outputs/validation/human_validation.gpkg, layer human_validation (opened in QGIS)

What it does, in this order:
1. Reads the CSV and checks it: the exact review-tool header, 81 unique review IDs that match the GeoPackage (same
   item and item type per review ID), and only allowed drop-down values (read from review_tool.html).
2. Backs up the CSV (read-only copy, named by its checksum) and the GeoPackage (SQLite backup API, consistent even
   while QGIS has the file open) into outputs/validation/backups/.
3. Refuses to run if the GeoPackage already holds a human value that differs from the CSV, or that the CSV would
   erase. Nothing entered in QGIS is ever overwritten.
4. Writes the seven mapped fields in one transaction. Values are copied verbatim; an empty CSV cell stays NULL.
   validation_status is NOT set: the review tool has no such field, and this script never invents a judgement.
5. Reads the values back and compares them with the CSV, then appends a record to
   outputs/validation/sync_log.json.

Run from the project root in the conda environment of environment.yml (`geo` in the original run;
GDAL/OGR is needed for the write: the GeoPackage's spatial-index
triggers use GDAL's ST_* SQL functions):
    python qgis/sync_human_validation.py          # sync
    python qgis/sync_human_validation.py --check  # report only
The sync is idempotent: if the GeoPackage already equals the CSV, nothing is written and no backup is made.

If QGIS has the layer open, reload it afterwards (right-click the layer > Reload, or reopen the project).
"""
import csv
import hashlib
import json
import re
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAL = ROOT / 'outputs/validation'
CSV_PATH = VAL / 'human_validation_results.csv'
GPKG = VAL / 'human_validation.gpkg'
TOOL = VAL / 'review_tool.html'
BACKUPS = VAL / 'backups'
LOG = VAL / 'sync_log.json'

CSV_COLS = ['review_order', 'review_id', 'item', 'item_type', 'human_change_type', 'human_bag_assessment',
            'human_register_action', 'human_confidence', 'human_notes', 'reviewer', 'review_date']
FIELD = {  # review-tool column -> GeoPackage field (the inverse of export_human_validation.py)
    'human_change_type': 'validated_change_type', 'human_bag_assessment': 'validated_bag_assessment',
    'human_register_action': 'recommended_register_action', 'human_confidence': 'validation_confidence',
    'human_notes': 'validation_notes', 'reviewer': 'reviewer', 'review_date': 'validation_date',
}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_csv():
    with open(CSV_PATH, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    if rows[0] != CSV_COLS:
        sys.exit(f'Unexpected CSV header: {rows[0]}')
    recs = [dict(zip(CSV_COLS, r)) for r in rows[1:] if r]
    ids = [r['review_id'] for r in recs]
    if len(recs) != 81 or len(set(ids)) != 81:
        sys.exit(f'Expected 81 unique review IDs, found {len(recs)} rows / {len(set(ids))} unique')
    return {r['review_id']: r for r in recs}


def allowed_values():
    text = TOOL.read_text(encoding='utf-8')
    return json.loads(re.search(r', OPTIONS = (\{.*?\}), HUMAN = ', text, re.S).group(1))


def main(check_only=False):
    recs = read_csv()
    options = allowed_values()
    bad = [(i, c, r[c]) for i, r in recs.items() for c, opts in options.items() if r[c] and r[c] not in opts]
    if bad:
        sys.exit(f'Values outside the review-tool options (nothing written): {bad}')

    con = sqlite3.connect(GPKG, timeout=30)
    con.row_factory = sqlite3.Row
    gp = {r['review_id']: dict(r) for r in con.execute(
        f'SELECT fid, review_id, item, item_type, {", ".join(FIELD.values())} FROM human_validation')}
    if set(gp) != set(recs):
        sys.exit('Review IDs in the CSV and the GeoPackage differ (nothing written)')
    mismatch = [i for i in recs if (recs[i]['item'], recs[i]['item_type']) != (gp[i]['item'], gp[i]['item_type'])]
    if mismatch:
        sys.exit(f'Item / item type differ between CSV and GeoPackage for {mismatch} (nothing written)')

    todo, conflicts = [], []
    for i, r in recs.items():
        for col, fld in FIELD.items():
            new = r[col] if r[col] != '' else None
            old = gp[i][fld]
            if old in ('',):
                old = None
            if old == new:
                continue
            if old is not None:  # a value entered in QGIS that the CSV would change or erase
                conflicts.append((i, fld, old, new))
            else:
                todo.append((i, fld, new))
    reviewed = sorted((i for i, r in recs.items() if any(r[c] for c in FIELD)), key=lambda i: int(recs[i]['review_order']))
    print(f'CSV: 81 items, {len(reviewed)} with human entries: {", ".join(reviewed)}')
    if conflicts:
        sys.exit(f'GeoPackage already holds different human values (nothing written): {conflicts}')
    print(f'{len(todo)} field values to write' + (' (check only, nothing written)' if check_only else ''))
    if check_only or not todo:
        con.close()
        return len(todo)

    # Backups first: the CSV (read-only, named by checksum) and the GeoPackage as it is now
    BACKUPS.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    csv_sha = sha256(CSV_PATH)
    csv_bak = BACKUPS / f'human_validation_results_{csv_sha[:12]}.csv'
    if not csv_bak.exists():
        shutil.copy2(CSV_PATH, csv_bak)
        csv_bak.chmod(0o444)
    assert sha256(csv_bak) == csv_sha
    gpkg_bak = BACKUPS / f'human_validation_before_sync_{stamp}.gpkg'
    n = 2
    while gpkg_bak.exists():
        gpkg_bak = BACKUPS / f'human_validation_before_sync_{stamp}_{n}.gpkg'; n += 1
    dst = sqlite3.connect(gpkg_bak)
    con.backup(dst)
    dst.execute('PRAGMA journal_mode=DELETE')
    dst.close()
    gpkg_bak.chmod(0o444)

    con.close()

    # Write through GDAL/OGR (it provides the ST_* functions used by the GeoPackage triggers), in one transaction.
    # Only the named attribute columns are updated; geometry and automated fields are not touched.
    from osgeo import gdal
    gdal.UseExceptions()
    lit = lambda v: 'NULL' if v is None else "'" + v.replace("'", "''") + "'"
    ds = gdal.OpenEx(str(GPKG), gdal.OF_VECTOR | gdal.OF_UPDATE)
    ds.StartTransaction()
    for i, fld, new in todo:
        ds.ExecuteSQL(f'UPDATE human_validation SET "{fld}" = {lit(new)} WHERE review_id = {lit(i)}')
    ds.CommitTransaction()
    ds = None

    # Verify: every mapped field equals the CSV (empty <-> NULL)
    con = sqlite3.connect(GPKG.as_uri() + '?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    after = {r['review_id']: dict(r) for r in con.execute(f'SELECT review_id, {", ".join(FIELD.values())} FROM human_validation')}
    con.close()
    diff = [(i, c) for i, r in recs.items() for c, f in FIELD.items() if (r[c] or None) != after[i][f]]
    assert not diff, diff
    assert sha256(CSV_PATH) == csv_sha, 'the CSV changed during the sync'

    log = json.loads(LOG.read_text()) if LOG.exists() else []
    log.append({'synced_utc': stamp, 'source_csv': str(CSV_PATH.relative_to(ROOT)), 'source_csv_sha256': csv_sha,
                'csv_backup': str(csv_bak.relative_to(ROOT)), 'gpkg_backup_before_sync': str(gpkg_bak.relative_to(ROOT)),
                'items_with_human_entries': reviewed, 'field_values_written': len(todo),
                'fields': FIELD, 'validation_status': 'not set (not part of the review-tool export)'})
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False))
    print(f'Written {len(todo)} values for {len(reviewed)} items; verified identical to the CSV.')
    print(f'Backups: {csv_bak.relative_to(ROOT)}, {gpkg_bak.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    main(check_only='--check' in sys.argv)
