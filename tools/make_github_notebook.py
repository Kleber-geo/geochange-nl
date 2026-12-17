"""Make a lightweight, GitHub-friendly copy of an executed notebook.

What changes (outputs only; the code and markdown cells are untouched, apart from one note added to the first cell):
- PNG figure outputs are re-encoded as JPEG previews, at most MAX_WIDTH px wide. The full-resolution figures are
  saved separately in outputs/figures/ by the notebook itself.
- Very large HTML outputs (the inline Folium map, about 4 MB) are replaced by a short note that links to the
  saved HTML file. GitHub does not run the map's JavaScript anyway.
- The output is checked for local absolute paths; the script stops if it finds one.

Usage (from the project root, in the conda environment of environment.yml):
    python tools/make_github_notebook.py local/geochange_nl_full.ipynb geochange_nl.ipynb
"""
import base64
import io
import re
import sys

import nbformat
from PIL import Image

MAX_WIDTH = 1100          # px; enough to read labels in the GitHub viewer
JPEG_QUALITY = 82
MAX_HTML_BYTES = 200_000  # larger HTML outputs are replaced by a note
NOTE_MARKER = '<!-- github-version-note -->'
NOTE = f"""

{NOTE_MARKER}
> **GitHub version of the notebook.** To keep the file small, figure outputs are shown as downscaled JPEG previews
> and the large inline interactive-map output is replaced by a link. The code is unchanged. Full-resolution figures
> are in `outputs/figures/`, and the interactive map is `outputs/interactive/geochange_nl.html`. Re-running the
> notebook recreates the full outputs; `tools/make_github_notebook.py` makes this light copy again.
"""
LOCAL_PATH = re.compile(r'/(Users|home)/[^/\s"\']+/|[A-Za-z]:\\\\Users\\\\')


def png_to_jpeg(b64):
    img = Image.open(io.BytesIO(base64.b64decode(b64)))
    if img.mode in ('RGBA', 'LA', 'P'):
        img = img.convert('RGBA')
        background = Image.new('RGB', img.size, 'white')
        background.paste(img, mask=img.split()[-1])
        img = background
    else:
        img = img.convert('RGB')
    if img.width > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, round(img.height * MAX_WIDTH / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=JPEG_QUALITY, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode('ascii'), img.size


def lighten(nb):
    stats = {'png_to_jpeg': 0, 'html_replaced': 0}
    for cell in nb.cells:
        if cell.cell_type != 'code':
            continue
        for out in cell.get('outputs', []):
            data = out.get('data')
            if not data:
                continue
            if 'image/png' in data:
                jpeg, (w, h) = png_to_jpeg(data['image/png'])
                del data['image/png']
                data['image/jpeg'] = jpeg
                out.get('metadata', {}).pop('image/png', None)
                stats['png_to_jpeg'] += 1
            html = data.get('text/html')
            if html and len(''.join(html)) > MAX_HTML_BYTES:
                size_mb = len(''.join(html)) / 1e6
                data.pop('text/html')
                data['text/markdown'] = (f'*Large HTML output ({size_mb:.1f} MB, the inline interactive map) removed in the '
                                         'GitHub version. Open `outputs/interactive/geochange_nl.html` in a browser '
                                         '(see the README for browser notes).*')
                data['text/plain'] = '[interactive map output removed in the GitHub version]'
                stats['html_replaced'] += 1
    first = nb.cells[0]
    if NOTE_MARKER not in first.source:
        first.source = first.source.rstrip() + NOTE
    nb.metadata['geochange_github_version'] = {
        'note': 'Lightweight copy: PNG outputs re-encoded as JPEG previews, large HTML outputs replaced by a link.',
        'max_width_px': MAX_WIDTH, 'jpeg_quality': JPEG_QUALITY}
    return stats


def main(src, dst):
    nb = nbformat.read(src, as_version=4)
    stats = lighten(nb)
    text = nbformat.writes(nb)
    hits = sorted(set(m.group(0) for m in LOCAL_PATH.finditer(text)))
    if hits:
        sys.exit(f'Stopped: local absolute path(s) found in the notebook: {hits}. Clear those outputs first.')
    nbformat.validate(nb)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{src} -> {dst}: {stats["png_to_jpeg"]} figures as JPEG previews, {stats["html_replaced"]} large HTML '
          f'outputs replaced; {len(text.encode()) / 1e6:.1f} MB')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
