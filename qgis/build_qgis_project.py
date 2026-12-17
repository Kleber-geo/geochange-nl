"""Build the QGIS project GeoChange_NL.qgz (project root) from existing files. No data is changed, no analysis is run.

Prerequisites (both in the `geo` env, from the project root):
    python qgis/build_qgis_data.py                  # QGIS copies of the result layers + image VRTs (qgis/)
    python qgis/create_human_validation_gpkg.py     # editable outputs/validation/human_validation.gpkg (empty)

Then run with the Python that ships with QGIS (QGIS 3.32 here), from the project root:
    PYTHONPATH=/Applications/QGIS.app/Contents/Resources/python QT_QPA_PLATFORM=offscreen \
        /Applications/QGIS.app/Contents/MacOS/bin/python3.9 qgis/build_qgis_project.py

The project uses relative paths and CRS EPSG:28992, and opens on the study area. The drop-down options of the
validation form are read from outputs/validation/review_tool.html, so QGIS and the HTML tool use identical values.
"""
import json
import os
import re
import sys
from pathlib import Path

QGIS_APP = Path('/Applications/QGIS.app/Contents')
os.environ.setdefault('PROJ_DATA', str(QGIS_APP / 'Resources/proj'))
os.environ.setdefault('PROJ_LIB', str(QGIS_APP / 'Resources/proj'))
os.environ.setdefault('GDAL_DATA', str(QGIS_APP / 'Resources/gdal'))
os.environ['GDAL_PAM_ENABLED'] = 'NO'  # while building, never write .aux.xml files anywhere

from qgis.core import (Qgis, QgsAction, QgsApplication, QgsAttributeEditorContainer, QgsAttributeEditorField,  # noqa: E402
                       QgsBookmark, QgsCategorizedSymbolRenderer, QgsConditionalStyle, QgsCoordinateReferenceSystem,
                       QgsEditFormConfig, QgsEditorWidgetSetup, QgsFillSymbol, QgsLayerTreeModel,
                       QgsLinePatternFillSymbolLayer, QgsMapLayerStyle, QgsMapThemeCollection,
                       QgsMultiBandColorRenderer, QgsPalLayerSettings, QgsProject, QgsRasterLayer,
                       QgsReferencedRectangle, QgsRendererCategory, QgsRuleBasedRenderer, QgsSimpleFillSymbolLayer,
                       QgsSingleSymbolRenderer, QgsTextBufferSettings, QgsTextFormat, QgsVectorLayer,
                       QgsVectorLayerSimpleLabeling)
from qgis.PyQt.QtCore import Qt  # noqa: E402
from qgis.PyQt.QtGui import QColor, QFont  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QDIR = ROOT / 'qgis'
GPKG = QDIR / 'geochange_nl_qgis.gpkg'
VAL_GPKG = ROOT / 'outputs/validation/human_validation.gpkg'
PROJECT_FILE = ROOT / 'GeoChange_NL.qgz'
RD = QgsCoordinateReferenceSystem('EPSG:28992')
assert RD.isValid() and RD.authid() == 'EPSG:28992', 'PROJ database not found'

# Drop-down options: exactly those of the HTML review tool
_tool = (ROOT / 'outputs/validation/review_tool.html').read_text(encoding='utf-8')
TOOL_OPTIONS = json.loads(re.search(r', OPTIONS = (\{.*?\}), HUMAN = ', _tool, re.S).group(1))
VALUE_MAPS = {
    'validated_change_type': TOOL_OPTIONS['human_change_type'],
    'validated_bag_assessment': TOOL_OPTIONS['human_bag_assessment'],
    'recommended_register_action': TOOL_OPTIONS['human_register_action'],
    'validation_confidence': TOOL_OPTIONS['human_confidence'],
    'validation_status': ['in progress', 'reviewed', 'needs second opinion'],  # empty = not yet reviewed
}
HUMAN_FIELDS = ['validation_status', 'validated_change_type', 'validated_bag_assessment',
                'recommended_register_action', 'validation_confidence', 'validation_notes', 'reviewer',
                'validation_date']
QGIS_NULL = '{2839923C-8B7D-419E-B84B-CA2FE9B80EC7}'  # QGIS's code for "NULL" in a Value Map

QgsApplication.setPrefixPath(str(QGIS_APP / 'MacOS'), True)
app = QgsApplication([], True)  # GUI-enabled (offscreen) so a map canvas can store the initial extent
app.initQgis()
from qgis.gui import QgsMapCanvas  # noqa: E402

project = QgsProject.instance()
project.clear()
project.setFileName(str(PROJECT_FILE))
project.setFilePathStorage(Qgis.FilePathType.Relative)
project.setCrs(RD)
project.setTitle('GeoChange NL – building mutations Leeuwesteyn 2022 → 2026')
md = project.metadata()
md.setAuthor('Kleber Pereira')
md.setAbstract('Independent, educational proof of concept (not an official Rijksvastgoedbedrijf project). AI roof '
               'instances (SAM 3) for 2022 and 2026, temporal change groups G1–G40, BAG comparison and the 81 review '
               'items (P001–P041, G1–G40) with an editable manual-validation layer. All classes are automated '
               'candidates, except the items reviewed by a person (marked ✓). Aerial imagery: Beeldmateriaal Nederland / PDOK (CC BY 4.0). BAG: Kadaster / '
               'PDOK (Public Domain Mark 1.0). BAG snapshot of December 2026, drawn over both image years.')
project.setMetadata(md)


# ---------------------------------------------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------------------------------------------
def set_abstract(lyr, text):
    if hasattr(lyr, 'setAbstract'):
        lyr.setAbstract(text)
    else:
        lyr.serverProperties().setAbstract(text)


def vector(path, layer, title, abstract):
    lyr = QgsVectorLayer(f'{path}|layername={layer}', title, 'ogr')
    assert lyr.isValid(), layer
    set_abstract(lyr, abstract)
    return lyr


def raster(name, title, abstract):
    lyr = QgsRasterLayer(str(QDIR / f'{name}.vrt'), title)
    assert lyr.isValid(), name
    lyr.setRenderer(QgsMultiBandColorRenderer(lyr.dataProvider(), 1, 2, 3))  # true colour, no stretch
    set_abstract(lyr, abstract)
    return lyr


def outline(color, width=0.5, style='solid', fill=None):
    return QgsFillSymbol.createSimple({'color': fill or '0,0,0,0', 'style': 'solid' if fill else 'no',
                                       'outline_color': color, 'outline_width': str(width),
                                       'outline_style': style, 'joinstyle': 'round'})


def filled(color, alpha=110, outline_color=None, width=0.4, hatch=False):
    c = QColor(color)
    if hatch:  # "no real change" categories are hatched, so they read differently also without colour
        sym = outline(outline_color or '#4d4d4d', width)
        hl = QgsLinePatternFillSymbolLayer(); hl.setLineAngle(45); hl.setDistance(1.2); hl.setLineWidth(0.35)
        hl.setColor(c); sym.appendSymbolLayer(hl)
        bg = QgsSimpleFillSymbolLayer(QColor(c.red(), c.green(), c.blue(), 70)); bg.setStrokeStyle(Qt.NoPen)
        sym.insertSymbolLayer(0, bg)
        return sym
    return outline(outline_color or color, width, fill=f'{c.red()},{c.green()},{c.blue()},{alpha}')


def categorized(lyr, field, cats):
    lyr.setRenderer(QgsCategorizedSymbolRenderer(field, [QgsRendererCategory(v, s, lab) for v, s, lab in cats]))


def labels(lyr, expr, size=9, color='#ffffff', buffer='#191919', bold=True):
    s = QgsPalLayerSettings(); s.fieldName = expr; s.isExpression = True
    s.placement = Qgis.LabelPlacement.OverPoint
    fmt = QgsTextFormat(); f = QFont('Helvetica'); f.setBold(bold); fmt.setFont(f); fmt.setSize(size)
    fmt.setColor(QColor(color))
    b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(1.0); b.setColor(QColor(buffer)); fmt.setBuffer(b)
    s.setFormat(fmt)
    lyr.setLabeling(QgsVectorLayerSimpleLabeling(s)); lyr.setLabelsEnabled(True)


def read_only_form(lyr, editable=()):
    cfg = lyr.editFormConfig()
    for i, f in enumerate(lyr.fields()):
        cfg.setReadOnly(i, f.name() not in editable)
    lyr.setEditFormConfig(cfg)


def sort_table(lyr, expr):
    cfg = lyr.attributeTableConfig(); cfg.update(lyr.fields())
    cfg.setSortExpression(expr); cfg.setSortOrder(Qt.AscendingOrder)
    lyr.setAttributeTableConfig(cfg)


def closeup_widget_and_action(lyr):
    # Show the close-up PNG (2022 | 2026) in the feature form; the path is relative to the project folder
    lyr.setEditorWidgetSetup(lyr.fields().indexOf('closeup'), QgsEditorWidgetSetup('ExternalResource', {
        'DocumentViewer': 1, 'DocumentViewerHeight': 0, 'DocumentViewerWidth': 0, 'FileWidget': True,
        'FileWidgetButton': False, 'RelativeStorage': 1, 'StorageMode': 0, 'UseLink': True, 'FullUrl': False}))
    act = QgsAction(QgsAction.OpenUrl, 'Open close-up image (2022 | 2026)',
                    'file://[% @project_home %]/[% "closeup" %]', False)
    act.setActionScopes({'Feature', 'Canvas', 'Field'})
    lyr.actions().addAction(act)


# ---------------------------------------------------------------------------------------------------------------
# Layers
# ---------------------------------------------------------------------------------------------------------------
L = {}
L['img26'] = raster('aerial_2026_16cm', 'Aerial 2026 – 16 cm (analysis grid)',
                    'PDOK Luchtfoto 2026_orthoHR resampled to 16 cm (the grid SAM 3 was run on). Acquisition '
                    'window 2026-01-01 – 2026-06-01; exact flight date unknown. © Beeldmateriaal.nl, CC BY 4.0.')
L['img22'] = raster('aerial_2022_16cm', 'Aerial 2022 – 16 cm (same grid as 2026)',
                    'PDOK Luchtfoto 2022_orthoHR resampled onto the 2026 16 cm grid. Acquisition window '
                    '2022-01-01 – 2022-06-01. Roofs lie 0.5–1.8 m further south than in 2026 (relief '
                    'displacement), so compare objects, not pixels. © Beeldmateriaal.nl, CC BY 4.0.')
L['img26_8'] = raster('aerial_2026_8cm', 'Aerial 2026 – 8 cm original (detail)',
                      'Original 8 cm download, unchanged. © Beeldmateriaal.nl, CC BY 4.0.')
L['img22_8'] = raster('aerial_2022_8cm', 'Aerial 2022 – 8 cm original (detail)',
                      'Original 8 cm download, unchanged. © Beeldmateriaal.nl, CC BY 4.0.')

L['aoi'] = vector(GPKG, 'study_area', 'Study area 250 × 250 m (Leeuwesteyn)',
                  'Bounding box 133500, 456000, 133750, 456250 (EPSG:28992).')
sym = outline('#ffffff', 1.2); dash = outline('#191919', 0.5, 'dash')  # keep a reference (PyQGIS ownership)
sym.appendSymbolLayer(dash.symbolLayer(0).clone())
L['aoi'].setRenderer(QgsSingleSymbolRenderer(sym))

# BAG register by status (outline colours as in the close-ups)
L['bag'] = vector(GPKG, 'bag_buildings_2026', 'BAG pand by status (snapshot Dec 2026)',
                  'BAG pand clipped to the study area, standing buildings only. Snapshot of 2026-12-11, drawn over '
                  'both image years. Kadaster / PDOK, Public Domain Mark 1.0.')
categorized(L['bag'], 'status', [
    ('Pand in gebruik', outline('#ffe600', 0.45), 'Pand in gebruik'),
    ('Bouw gestart', outline('#ff3df5', 0.55, 'dash'), 'Bouw gestart'),
])
L['removed'] = vector(GPKG, 'bag_removed_records', 'BAG removed records (gesloopt / niet gerealiseerd / ten onrechte)',
                      'BAG records that are no longer standing buildings, with their document date.')
L['removed'].setRenderer(QgsSingleSymbolRenderer(outline('#dc3c3d', 0.7, 'dot')))
labels(L['removed'], '"status"', size=7, color='#dc3c3d', buffer='#ffffff', bold=False)

# AI roof instances (SAM 3)
L['ai26'] = vector(GPKG, 'ai_roof_instances_2026', 'AI roof instances 2026 (SAM 3, n = 34)',
                   'SAM 3 "building roof" instances on the 2026 16 cm image. Scores are model confidences, not '
                   'probabilities. A missing instance is not evidence that a building is absent.')
L['ai26'].setRenderer(QgsSingleSymbolRenderer(outline('#ffffff', 0.6)))
L['ai22'] = vector(GPKG, 'ai_roof_instances_2022', 'AI roof instances 2022 (SAM 3, n = 29)',
                   'SAM 3 "building roof" instances on the 2022 16 cm image (same settings as 2026).')
L['ai22'].setRenderer(QgsSingleSymbolRenderer(outline('#ff8c42', 0.6, 'dash')))
L['ai26'].setDisplayExpression('\'AI 2026 #\' || "ai_id" || \' (score \' || format_number("score", 2) || \')\'')
L['ai22'].setDisplayExpression('\'AI 2022 #\' || "instance_id" || \' (score \' || format_number("score", 2) || \')\'')

# Temporal change groups by interpretation domain
L['groups'] = vector(GPKG, 'change_groups_2022_2026', 'Change groups G1–G40 by interpretation domain',
                     'Phase 3 groups of matched AI roof instances (2 m tolerance) with the Phase 5 change typology. '
                     'Automated candidates, unvalidated.')
categorized(L['groups'], 'interpretation_domain', [
    ('physical change with footprint mutation', filled('#f47230', 120), 'Physical change, footprint mutation (9)'),
    ('physical change without footprint mutation', filled('#6a4ce2', 120), 'Physical change, no footprint mutation (4)'),
    ('temporary structure', filled('#00b894', 120), 'Temporary structure (2)'),
    ('uncertain', filled('#9a9a9a', hatch=True), 'Uncertain (6)'),
    ('segmentation error', filled('#5c5c5c', hatch=True, outline_color='#191919'), 'Segmentation error (6)'),
    ('no change', filled('#257de0', 90), 'No change (13)'),
])
labels(L['groups'], '"review_id"', size=8)
L['groups'].setDisplayExpression('"review_id" || \' – \' || "interpretation_domain"')

# BAG comparison 2026
L['bagcmp'] = vector(GPKG, 'bag_buildings_2026', 'BAG pand by AI correspondence category',
                     'Spatial correspondence between each BAG pand and the 2026 AI roof instances (2 m tolerance). '
                     '"Not detected" is an AI omission (unverified), never evidence of demolition.')
categorized(L['bagcmp'], 'review_category', [
    (1, filled('#257de0', 120, width=0.3), 'Good spatial correspondence (117)'),
    (2, filled('#f2a600', 150, width=0.3), 'Partial correspondence / possible geometry discrepancy (12)'),
    (3, filled('#bdbdbd', 130, '#7a7a7a', 0.3), 'Not detected by AI – AI omission, unverified (134)'),
    (5, filled('#ee7fac', 130, width=0.3), 'Bouw gestart: construction status / acquisition date (66)'),
    (0, filled('#ffffff', 120, '#4d4d4d', 0.3), 'Not assessable – study-area edge (2)'),
])
L['aicmp'] = vector(GPKG, 'ai_roof_instances_2026', 'AI roof instances 2026 by BAG category',
                    'Each 2026 AI roof instance classified by its correspondence with BAG.')
categorized(L['aicmp'], 'review_category', [
    (1, outline('#257de0', 0.8), 'Good spatial correspondence (28)'),
    (5, outline('#ee7fac', 0.9), 'Construction inside Bouw gestart (3)'),
    (6, outline('#00b894', 0.9), 'Temporary structure or uncertain object (2)'),
    (4, outline('#f47230', 1.0), 'AI structure without BAG footprint – unverified (1)'),
])
L['corr'] = vector(GPKG, 'bag_ai_correspondence_groups', 'BAG–AI correspondence groups (n:m)',
                   'Groups of linked BAG pand and AI roof instances (union-find, many-to-many).')
L['corr'].setRenderer(QgsSingleSymbolRenderer(outline('#1b4f9c', 0.6, 'dash')))
labels(L['corr'], '"corr_group" || \' (\' || "relation" || \')\'', size=7)
for k in ('bag', 'bagcmp'):
    L[k].setDisplayExpression('\'BAG \' || "identificatie" || \' – \' || "status"')

# ---------------------------------------------------------------------------------------------------------------
# Manual validation layer (editable; the only layer meant to be edited)
# ---------------------------------------------------------------------------------------------------------------
V = L['val'] = vector(VAL_GPKG, 'human_validation', 'Manual validation – 81 review items (P001–P041, G1–G40)',
                      'Editable. One feature per review item. Automated fields are read-only; only the human fields '
                      '(validation_*, reviewer) are edited, by the reviewer. Export with the layer action '
                      '"Export validation to CSV (review-tool format)".')

# An item counts as reviewed if its status is "reviewed", or if it has no status but carries a human judgement.
# The second case covers entries made in the HTML review tool and copied in by qgis/sync_human_validation.py: the
# review tool has no status field, and the sync never invents one.
HAS_ENTRY = ('length(coalesce("validated_change_type", \'\') || coalesce("validated_bag_assessment", \'\') || '
             'coalesce("recommended_register_action", \'\') || coalesce("validation_confidence", \'\') || '
             'coalesce("validation_notes", \'\')) > 0')
NO_STATUS = '("validation_status" IS NULL OR trim("validation_status") = \'\')'
REVIEWED = f'("validation_status" = \'reviewed\' OR ({NO_STATUS} AND {HAS_ENTRY}))'


# Style 1 (default): by validation status, so reviewed and unreviewed items are distinguishable
def status_renderer():
    root = QgsRuleBasedRenderer.Rule(None)
    for label, expr, sym in [
        ('Not yet reviewed', f'{NO_STATUS} AND NOT ({HAS_ENTRY})', outline('#00e5ff', 0.9, 'dash')),
        ('In progress', '"validation_status" = \'in progress\'', outline('#fbb315', 1.1)),
        ('Reviewed (human judgement recorded)', REVIEWED, outline('#0aac23', 1.1, fill='10,172,35,70')),
        ('Needs second opinion', '"validation_status" = \'needs second opinion\'', outline('#b04ce2', 1.1)),
    ]:
        root.appendChild(QgsRuleBasedRenderer.Rule(sym, filterExp=expr, label=label))
    return QgsRuleBasedRenderer(root)


# Style 3: by the reviewer's change type (reviewed items only); same colours as outputs/figures/human_validation_overview.png
HUMAN_TYPE_STYLE = {
    'physical change: new building or extension': ('#f47230', False),
    'temporary structure': ('#00b894', False),
    'physical change: demolition or removal': ('#6a4ce2', False),
    'segmentation error: missed building (omission)': ('#8c8c8c', True),
    'cannot determine from imagery': ('#d9d9d9', True),
}


def human_type_renderer():
    root = QgsRuleBasedRenderer.Rule(None)
    for value in VALUE_MAPS['validated_change_type']:
        col, hatch = HUMAN_TYPE_STYLE.get(value, ('#ffffff', True))
        root.appendChild(QgsRuleBasedRenderer.Rule(filled(col, 170, '#191919', 0.5, hatch=hatch),
                                                    filterExp=f'"validated_change_type" = \'{value}\'',
                                                    label=f'Reviewer: {value}'))
    root.appendChild(QgsRuleBasedRenderer.Rule(outline('#191919', 0.5, 'dash'), filterExp=f'NOT ({HAS_ENTRY})',
                                                label='Not yet reviewed (automated candidate only)'))
    return QgsRuleBasedRenderer(root)


def priority_renderer():
    r = QgsCategorizedSymbolRenderer('review_group', [
        QgsRendererCategory('High', outline('#dc3c3d', 1.2), 'High priority (P001, P002)'),
        QgsRendererCategory('Medium', outline('#fbb315', 0.9), 'Medium priority (P003–P041)'),
        QgsRendererCategory('Change group', outline('#00e5ff', 0.7, 'dash'), 'Temporal change group (G1–G40)')])
    return r


V.setRenderer(priority_renderer())
labels(V, f'"review_id" || if({REVIEWED}, \' ✓\', \'\')', size=9)
by_priority = QgsMapLayerStyle(); by_priority.readFromLayer(V)
V.setRenderer(human_type_renderer())
by_human_type = QgsMapLayerStyle(); by_human_type.readFromLayer(V)
V.setRenderer(status_renderer())
sm = V.styleManager(); sm.renameStyle(sm.currentStyle(), 'By validation status')
sm.addStyle('By priority (High / Medium / change group)', by_priority)
sm.addStyle("By reviewer's change type", by_human_type)
sm.setCurrentStyle('By validation status')

V.setDisplayExpression('"review_id" || \' – \' || "object_label"')
V.setMapTipTemplate('<b>[% "review_id" %]</b> – [% "object_label" %]<br>'
                    f'Status: [% coalesce("validation_status", if({HAS_ENTRY}, \'reviewed (entries from the review tool)\', \'not yet reviewed\')) %]<br>'
                    'Reviewer\'s change type: [% coalesce("validated_change_type", \'–\') %]<br>'
                    '[% coalesce(nullif("auto_bag_category", \'\'), "auto_interpretation_domain") %]')
ALIASES = {
    'review_id': 'Review ID', 'review_order': 'Review order', 'review_group': 'Review group',
    'object_label': 'Object (BAG / AI / group)', 'item': 'Object ID', 'item_type': 'Object type',
    'bag_identificatie': 'BAG identificatie(s)', 'ai_ids_2026': 'AI instance(s) 2026', 'ai_ids_2022': 'AI instance(s) 2022',
    'closeup': 'Close-up 2022 | 2026',
    'preliminary_visual_interpretation': 'Preliminary note by AI assistant (not a validation)',
    'validation_status': 'Validation status', 'validated_change_type': 'Validated change type',
    'validated_bag_assessment': 'Validated BAG assessment', 'recommended_register_action': 'Recommended register action',
    'validation_confidence': 'Confidence', 'validation_notes': 'Notes', 'reviewer': 'Reviewer',
    'validation_date': 'Validation date',
}
for f, a in ALIASES.items():
    V.setFieldAlias(V.fields().indexOf(f), a)
for f, opts in VALUE_MAPS.items():
    V.setEditorWidgetSetup(V.fields().indexOf(f), QgsEditorWidgetSetup(
        'ValueMap', {'map': [{'— (empty)': QGIS_NULL}] + [{o: o} for o in opts]}))
V.setEditorWidgetSetup(V.fields().indexOf('validation_notes'), QgsEditorWidgetSetup('TextEdit', {'IsMultiline': True, 'UseHtml': False}))
V.setEditorWidgetSetup(V.fields().indexOf('reviewer'), QgsEditorWidgetSetup('TextEdit', {'IsMultiline': False}))
V.setEditorWidgetSetup(V.fields().indexOf('validation_date'), QgsEditorWidgetSetup('DateTime', {
    'allow_null': True, 'calendar_popup': True, 'field_format': 'yyyy-MM-dd', 'display_format': 'yyyy-MM-dd',
    'field_iso_format': False}))
for f in ('preliminary_visual_interpretation', 'auto_reason', 'bag_context'):
    V.setEditorWidgetSetup(V.fields().indexOf(f), QgsEditorWidgetSetup('TextEdit', {'IsMultiline': True}))
closeup_widget_and_action(V)
closeup_widget_and_action(L['groups'])

# Attribute form: tab 1 = what is needed to validate, tab 2 = all automated fields (read-only)
cfg = V.editFormConfig()
cfg.setLayout(Qgis.AttributeFormLayout.DragAndDrop if hasattr(Qgis, 'AttributeFormLayout') else QgsEditFormConfig.TabLayout)
root = cfg.invisibleRootContainer(); root.clear()
def group_box(c):
    if hasattr(Qgis, 'AttributeEditorContainerType'):
        c.setType(Qgis.AttributeEditorContainerType.GroupBox)
    else:
        c.setIsGroupBox(True)
def add_fields(container, names):
    for n in names:
        container.addChildElement(QgsAttributeEditorField(n, V.fields().indexOf(n), container))
tab1 = QgsAttributeEditorContainer('Validate', root)
box_id = QgsAttributeEditorContainer('Item (automated, read-only)', tab1); group_box(box_id)
add_fields(box_id, ['review_id', 'object_label', 'priority', 'auto_interpretation_domain', 'auto_bag_category'])
box_img = QgsAttributeEditorContainer('Close-up: 2022 (left) | 2026 (right)', tab1); group_box(box_img)
add_fields(box_img, ['closeup', 'preliminary_visual_interpretation'])
box_h = QgsAttributeEditorContainer('Your judgement (human fields)', tab1); group_box(box_h)
add_fields(box_h, HUMAN_FIELDS)
for c in (box_id, box_img, box_h):
    tab1.addChildElement(c)
tab2 = QgsAttributeEditorContainer('Automated result and identifiers (read-only)', root)
add_fields(tab2, [f.name() for f in V.fields() if f.name() not in HUMAN_FIELDS + ['fid']])
root.addChildElement(tab1); root.addChildElement(tab2)
for i, f in enumerate(V.fields()):
    cfg.setReadOnly(i, f.name() not in HUMAN_FIELDS)
V.setEditFormConfig(cfg)

# Attribute table: review order, reviewed rows highlighted
sort_table(V, '"review_order"')
done = QgsConditionalStyle(REVIEWED); done.setBackgroundColor(QColor('#d9f2dc'))
prog = QgsConditionalStyle('"validation_status" IN (\'in progress\', \'needs second opinion\')'); prog.setBackgroundColor(QColor('#fff1cc'))
V.conditionalStyles().setRowStyles([done, prog])

# Export action (attribute table ▸ Actions): same CSV structure as the HTML review tool
EXPORT_CODE = '''import os, runpy
from qgis.core import QgsProject
from qgis.PyQt.QtWidgets import QMessageBox
prj = QgsProject.instance(); home = prj.homePath()
lyr = prj.mapLayer('[% @layer_id %]')
if lyr is not None and lyr.isModified():
    QMessageBox.warning(None, 'GeoChange NL', 'Save your edits first (Toggle Editing, then Save), and run the export again.')
else:
    out = os.path.join(home, 'outputs', 'validation', 'human_validation_results.csv')
    go = (not os.path.exists(out)) or QMessageBox.question(None, 'GeoChange NL', out + ' already exists. Overwrite it?') == QMessageBox.Yes
    if go:
        export = runpy.run_path(os.path.join(home, 'qgis', 'export_human_validation.py'))['export']
        path, n, nr = export(home, overwrite=True)
        QMessageBox.information(None, 'GeoChange NL', 'Exported 81 items to\\n%s\\n%d with human entries, %d with status "reviewed".' % (path, n, nr))
'''
exp = QgsAction(QgsAction.GenericPython, 'Export validation to CSV (review-tool format)', EXPORT_CODE, False)
exp.setActionScopes({'Layer'})
V.actions().addAction(exp)

for k in ('groups', 'bag', 'bagcmp', 'ai26', 'ai22', 'aicmp', 'removed', 'corr', 'aoi'):
    read_only_form(L[k])
    L[k].setReadOnly(True)  # only the validation layer can be edited
L['groups'].setOpacity(0.85); L['bagcmp'].setOpacity(0.8)

# ---------------------------------------------------------------------------------------------------------------
# Layer tree (top = drawn last), map themes
# ---------------------------------------------------------------------------------------------------------------
root = project.layerTreeRoot()
TREE = [
    ('Manual validation (editable)', ['val']),
    ('Temporal change 2022 → 2026', ['groups']),
    ('BAG comparison 2026 (AI vs register)', ['aicmp', 'corr', 'bagcmp']),
    ('BAG register (snapshot Dec 2026)', ['removed', 'bag']),
    ('AI roof instances (SAM 3)', ['ai26', 'ai22']),
    ('Study area', ['aoi']),
    ('Aerial imagery (PDOK Beeldmateriaal, CC BY 4.0)', ['img26', 'img22', 'img26_8', 'img22_8']),
]
NODES = {}
for gname, keys in TREE:
    g = root.addGroup(gname)
    for k in keys:
        project.addMapLayer(L[k], False)
        NODES[k] = g.addLayer(L[k])


def show(visible):
    for k, n in NODES.items():
        n.setItemVisibilityChecked(k in visible)
    for g in root.children():
        g.setItemVisibilityChecked(True)


model = QgsLayerTreeModel(root)
THEMES = {
    '1 Validation on 2026 imagery': {'val', 'aoi', 'img26', 'img22'},
    '2 Validation on 2022 imagery': {'val', 'aoi', 'img22'},
    '3 Temporal change detection 2022 → 2026': {'val', 'groups', 'ai26', 'ai22', 'aoi', 'img26', 'img22'},
    '4 BAG comparison 2026': {'val', 'aicmp', 'bagcmp', 'removed', 'aoi', 'img26', 'img22'},
    '5 BAG status and AI 2026 on 2026 imagery': {'val', 'bag', 'removed', 'ai26', 'aoi', 'img26', 'img22'},
    '6 BAG status and AI 2022 on 2022 imagery': {'val', 'bag', 'removed', 'ai22', 'aoi', 'img22'},
    "7 Human validation: reviewer's change type on 2026 imagery": {'val', 'aoi', 'img26', 'img22'},
}
THEME_STYLE = {"7 Human validation: reviewer's change type on 2026 imagery": "By reviewer's change type"}
for name, vis in THEMES.items():
    show(vis)
    sm.setCurrentStyle(THEME_STYLE.get(name, 'By validation status'))  # a map theme also stores the layer style
    project.mapThemeCollection().insert(name, QgsMapThemeCollection.createThemeFromCurrentState(root, model))
sm.setCurrentStyle('By validation status')
show(THEMES['1 Validation on 2026 imagery'])  # initial state
for gname, _ in TREE:
    root.findGroup(gname).setExpanded(gname.startswith(('Manual', 'Aerial')))

# ---------------------------------------------------------------------------------------------------------------
# Bookmarks for every review item, initial extent, decorations
# ---------------------------------------------------------------------------------------------------------------
bm = project.bookmarkManager()
for f in sorted(V.getFeatures(), key=lambda f: f['review_order']):
    r = f.geometry().boundingBox(); r.grow(12)
    b = QgsBookmark(); b.setName(f"{f['review_id']} – {f['object_label']}")
    b.setGroup({'High': '1 High priority (P001, P002)', 'Change group': '2 Change groups G1–G40',
                'Medium': '3 Medium priority (P003–P041)'}[f['review_group']])
    b.setExtent(QgsReferencedRectangle(r, RD)); bm.addBookmark(b)

aoi_ext = next(L['aoi'].getFeatures()).geometry().boundingBox(); aoi_ext.grow(15)
project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(aoi_ext, RD))
project.viewSettings().setPresetFullExtent(QgsReferencedRectangle(aoi_ext, RD))
canvas = QgsMapCanvas(); canvas.setObjectName('theMapCanvas')  # its extent is saved with the project
canvas.setDestinationCrs(RD); canvas.resize(1400, 1000); canvas.setExtent(aoi_ext)

project.writeEntry('ScaleBar', '/Enabled', True); project.writeEntry('ScaleBar', '/Placement', 3)
project.writeEntry('NorthArrow', '/Enabled', True); project.writeEntry('NorthArrow', '/Placement', 1)
project.writeEntry('CopyrightLabel', '/Enabled', True)
project.writeEntry('CopyrightLabel', '/Label', 'Luchtfoto © Beeldmateriaal.nl (CC BY 4.0) · BAG © Kadaster (PDM 1.0) · '
                   'AI: SAM 3 (Meta) · automated candidates; items reviewed by a person are marked ✓')

ok = project.write()
if ok:   # QGIS stores the OS login name (saveUser); blank it so the published project reveals no local account
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from strip_project_login import strip_login
    strip_login(PROJECT_FILE)
print('written:', ok, PROJECT_FILE.name, '| layers:', len(project.mapLayers()), '| themes:',
      len(project.mapThemeCollection().mapThemes()), '| bookmarks:', len(bm.bookmarks()))
app.exitQgis()
sys.exit(0 if ok else 1)
