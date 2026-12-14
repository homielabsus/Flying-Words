"""Contact sheet of one 2D scene: every sprite of the scene (with its parts,
placed as the code places them) on the scene's own background, large and at
60 px, in art/previews/2d-<scene>.webp.

  blender -b --factory-startup -P art/tools/contact.py -- <scene> [<scene> ...]"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import fw, sheets

# The scene backgrounds in index.html (vertical gradient stops, top to bottom),
# with the ground colour the sprites stand on.
BG = {
    'sky': [(0, '#3fa9ff'), (.6, '#9edcff'), (1, '#e2f6ff')],
    'space': [(0, '#2c1a7a'), (1, '#090722')],
    'sea': [(0, '#5fe6f4'), (.45, '#22a0da'), (1, '#124a8c')],
    'rainbow': [(0, '#ffe9f6'), (.5, '#f6f0ff'), (1, '#dff1ff')],
    'sunset': [(0, '#3b1d78'), (.32, '#a13d8f'), (.55, '#ff6f7d'), (.68, '#ffb35c'), (1, '#ffb35c')],
    'snow': [(0, '#6aa6ff'), (.55, '#b8dbff'), (1, '#eef7ff')],
    'garden': [(0, '#86d3ff'), (.55, '#dcf4ff'), (1, '#fff1f8')],
    'dino': [(0, '#ffc874'), (.55, '#ffe9b8'), (1, '#e2f6c4')],
    'candy': [(0, '#ffd3ef'), (.6, '#efd8ff'), (1, '#dccbff')],
    'party': [(0, '#6a35d8'), (.55, '#b23fc0'), (1, '#ff5fa2')],
    'magic': [(0, '#1c1452'), (.5, '#4a2a8f'), (1, '#8a4fc0')],
    'pirate': [(0, '#2aa9e6'), (.4, '#8fdcf2'), (.62, '#ffeec2'), (1, '#ffeec2')],
    'safari': [(0, '#ff8f3d'), (.4, '#ffc15c'), (.72, '#fff0b0'), (1, '#fff0b0')],
    'spooky': [(0, '#150b3a'), (.45, '#3d1f78'), (.78, '#8a3f95'), (1, '#8a3f95')],
    'cinema': [(0, '#3a2a8a'), (.6, '#1c1450'), (1, '#0c0828')],
    'train': [(0, '#4fb4ff'), (.5, '#a8e0ff'), (.8, '#e8f8ff'), (1, '#e8f8ff')],
}
DARK = {'space', 'sunset', 'party', 'magic', 'spooky', 'cinema'}  # white labels

W, CELL_W, CELL_H, PAD = 1800, 340, 300, 24


def fit(img, w, h):
    H, Wd = img.shape[:2]
    k = min(w / Wd, h / H)
    return fw.resize(img, max(1, round(Wd * k)), max(1, round(H * k)))


def sheet(scene):
    man = json.load(open(os.path.join(fw.ART, 'manifest.json'), encoding='utf-8'))
    entries = [e for e in man['2d'] if e['scene'] == scene]
    cols = (W - PAD) // (CELL_W + PAD)
    rows = math.ceil(len(entries) / cols)
    H = 90 + rows * (CELL_H + PAD) + PAD
    out = fw.gradient(W, H, BG[scene])
    ink = '#ffffff' if scene in DARK else fw.INK
    title = sheets.label(f'{scene}: {len(entries)} sprites (large, and 60 px tall)', 34, ink)
    fw.paste(out, title, PAD, 14)
    for i, e in enumerate(entries):
        r, c = divmod(i, cols)
        x0, y0 = PAD + c * (CELL_W + PAD), 90 + r * (CELL_H + PAD)
        img, _ = sheets.assemble(e, 512)
        big = fit(img, CELL_W - 90, CELL_H - 50)
        fw.paste(out, big, x0 + (CELL_W - 90 - big.shape[1]) // 2, y0 + (CELL_H - 50 - big.shape[0]) // 2)
        small = fit(img, 80, 60)
        fw.paste(out, small, x0 + CELL_W - 85, y0 + (CELL_H - 50) // 2 - 30)
        name = os.path.basename(e['file'])[:-5]
        kb = (e['bytes'] + sum(p['bytes'] for p in e.get('parts', []))) / 1024
        fw.paste(out, sheets.label(f'{name}  {kb:.0f} KB', 20, ink), x0, y0 + CELL_H - 44)
    path = os.path.join(fw.ART, 'previews', f'2d-{scene}.webp')
    fw.save_image(out, path, quality=88)
    print('contact sheet:', path)


for s in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []):
    sheet(s)
