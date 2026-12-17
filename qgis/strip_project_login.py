"""Remove the operating-system login name that QGIS stores in a project file (attribute saveUser of <qgis>).

QGIS writes saveUser (the login name) and saveUserFull (the full name) every time it saves a project. The full
name is kept on purpose (it matches the project author); the login name is blanked so that a published .qgz does
not reveal a local account name. Everything else in the .qgz is copied byte for byte.

Usage (stdlib only; any Python 3, including the one bundled with QGIS), from the project root:
    python qgis/strip_project_login.py GeoChange_NL.qgz

Run it again after saving the project in the QGIS GUI and before committing. build_qgis_project.py calls it
automatically.
"""
import re
import sys
import zipfile
from pathlib import Path

SAVE_USER = re.compile(rb'(<qgis\b[^>]*?\ssaveUser=")[^"]*(")')


def strip_login(qgz):
    qgz = Path(qgz)
    with zipfile.ZipFile(qgz) as zin:
        items = [(info, zin.read(info.filename)) for info in zin.infolist()]
    changed = 0
    out = []
    for info, data in items:
        if info.filename.endswith('.qgs'):
            data, n = SAVE_USER.subn(rb'\1\2', data, count=1)
            changed += n
        out.append((info, data))
    tmp = qgz.with_suffix('.qgz.tmp')
    with zipfile.ZipFile(tmp, 'w') as zout:
        for info, data in out:
            zout.writestr(info, data)
    tmp.replace(qgz)
    return changed


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    n = strip_login(sys.argv[1])
    print(f'{sys.argv[1]}: saveUser blanked ({n} occurrence)')
