"""Export the QGIS validation layer to the CSV structure of the HTML review tool.

Input:  outputs/validation/human_validation.gpkg (layer human_validation), edited in QGIS
Output: outputs/validation/human_validation_results.csv, with exactly the columns of the review tool's
        "Export CSV": review_order, review_id, item, item_type, human_change_type, human_bag_assessment,
        human_register_action, human_confidence, human_notes, reviewer, review_date  (all 81 items, all values
        quoted). validation_status has no column in that structure and is not exported.

Two ways to run it:
- in QGIS: Attribute table of "Manual validation" ▸ Actions ▸ "Export validation to CSV (review-tool format)";
- in a terminal (any Python 3, standard library only), from the project root:
      python qgis/export_human_validation.py            # refuses to overwrite an existing CSV
      python qgis/export_human_validation.py --overwrite

Save your edits in QGIS first (Toggle Editing ▸ Save): only saved values are in the GeoPackage.
The GeoPackage is opened read-only.
"""
import sqlite3
import sys
from pathlib import Path

CSV_COLS = ['review_order', 'review_id', 'item', 'item_type', 'human_change_type', 'human_bag_assessment',
            'human_register_action', 'human_confidence', 'human_notes', 'reviewer', 'review_date']
GPKG_FIELD = {  # review-tool column <- GeoPackage field
    'review_order': 'review_order', 'review_id': 'review_id', 'item': 'item', 'item_type': 'item_type',
    'human_change_type': 'validated_change_type', 'human_bag_assessment': 'validated_bag_assessment',
    'human_register_action': 'recommended_register_action', 'human_confidence': 'validation_confidence',
    'human_notes': 'validation_notes', 'reviewer': 'reviewer', 'review_date': 'validation_date',
}


def export(root, out=None, overwrite=False):
    root = Path(root)
    gpkg = root / 'outputs/validation/human_validation.gpkg'
    out = Path(out) if out else root / 'outputs/validation/human_validation_results.csv'
    if out.exists() and not overwrite:
        raise FileExistsError(f'{out} exists; not overwritten')
    con = sqlite3.connect(gpkg.as_uri() + '?mode=ro', uri=True)
    sel = ', '.join(f'"{GPKG_FIELD[c]}"' for c in CSV_COLS)
    rows = con.execute(f'SELECT {sel}, validation_status FROM human_validation ORDER BY review_order').fetchall()
    con.close()
    if len(rows) != 81:
        raise ValueError(f'expected 81 review items, found {len(rows)}')
    q = lambda v: '"' + ('' if v is None else str(v)).replace('"', '""') + '"'  # same quoting as the review tool
    text = ','.join(CSV_COLS) + '\n' + '\n'.join(','.join(q(v) for v in r[:-1]) for r in rows) + '\n'
    out.write_text(text, encoding='utf-8')
    n_entries = sum(any(v not in (None, '') for v in r[4:-1]) for r in rows)
    n_reviewed = sum(r[-1] == 'reviewed' for r in rows)
    return out, n_entries, n_reviewed


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    try:
        out, n, nr = export(root, overwrite='--overwrite' in sys.argv)
    except FileExistsError as e:
        sys.exit(f'{e}. Use --overwrite to replace it.')
    print(f'{out}: 81 items, {n} with human entries, {nr} with status "reviewed"')
