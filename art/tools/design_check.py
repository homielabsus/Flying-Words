"""Design check for DESIGN.md's locked conditions 1 and 3. Exits 1 on a failure.

blender -b --factory-startup -P art/tools/design_check.py

1. Word-hue value contrast: every hue in index.html's SCENE_HUES against its scene's backdrop
   (art/2d/<scene>/backplate.webp, drawn 'cover', bottom-aligned; for a 3D world, its stage as photographed by
   stage3d.js in art/previews/stage3d/<world>-<size>.webp), in the word zone (middle 70% of the
   width, 20-70% of the height) of the stage at 1280x800 (833x704) and on a phone (686x1076).
   Pass: |word L* - backdrop median L*| >= 20 at both sizes, the hue is >= 30 degrees from the
   backdrop's own hue, and the backdrop's saturation is at most half the word's (95%).
2. Download budget: the art files index.html uses, per scene and in total, and the first screen
   (page + UI art + the heaviest 2D scene), against the projection (about 7.1 MB all, about 1.3 MB first screen)."""
import colorsys, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import disk_packs
import fw

ROOT = os.path.dirname(fw.ART)
PAGE = os.path.join(ROOT, 'index.html')
STAGES = {'1280x800': (833, 704), 'phone': (686, 1076)}
MIN_GAP, MIN_HUE, WORD_S, WORD_L = 20, 30, .95, .56
ALL_MB, FIRST_MB = 7.1, 1.3


def lab_L(rgb):  # sRGB 0-1 -> CIE L*
    c = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    Y = c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722
    return 116 * np.where(Y > 216 / 24389, np.cbrt(Y), (24389 / 27 * Y + 16) / 116) - 16


def word_zone(im, sw, sh):
    H, W = im.shape[:2]
    k = max(sw / W, sh / H); x0 = (sw - W * k) / 2; y0 = sh - H * k
    xs = ((np.arange(int(sw * .15), int(sw * .85)) - x0) / k).astype(int).clip(0, W - 1)
    ys = ((np.arange(int(sh * .2), int(sh * .7)) - y0) / k).astype(int).clip(0, H - 1)
    return np.clip(im[ys][:, xs][..., :3], 0, 1)


def hue_gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


page = open(PAGE, encoding='utf-8').read()
fails = []

print('1. Word-hue value contrast (gap >= %d L*, hue >= %d deg from the backdrop)' % (MIN_GAP, MIN_HUE))
m = re.search(r'const SCENE_HUES = (\{.*?\});', page, re.S)
hues = {k: [int(v) for v in vs.split(',')] for k, vs in re.findall(r"(\w+): \[([\d, ]+)\]", m.group(1))} if m else {}
if not hues:
    fails.append('no SCENE_HUES found in index.html')
for scene, pal in hues.items():
    path = os.path.join(fw.ART, '2d', scene, 'backplate.webp')
    shots = {size: os.path.join(fw.ART, 'previews', 'stage3d', f'{scene}-{size}.webp') for size in STAGES}
    if not os.path.exists(path) and not all(map(os.path.exists, shots.values())):
        fails.append(f'{scene}: no backplate or stage3d.js photographs to check against'); continue
    im = fw.load_rgba(path) if os.path.exists(path) else None
    for size, (sw, sh) in STAGES.items():
        z = word_zone(im if im is not None else fw.load_rgba(shots[size]), sw, sh)
        bg_L = float(np.median(lab_L(z)))
        mean = z.reshape(-1, 3).mean(0)
        bh, _, bs = colorsys.rgb_to_hls(*mean)
        bh *= 360
        line = f'  {scene:8} {size:9} backdrop L* {bg_L:5.1f}, hue {bh:3.0f}, sat {bs:.0%}:'
        if bs > WORD_S / 2:
            fails.append(f'{scene} {size}: backdrop saturation {bs:.0%} > {WORD_S / 2:.0%}')
        for h in pal:
            wl = float(lab_L(np.array(colorsys.hls_to_rgb(h / 360, WORD_L, WORD_S))))
            ok = abs(wl - bg_L) >= MIN_GAP and hue_gap(h, bh) >= MIN_HUE
            line += f'  {h}: {wl - bg_L:+.1f}{"" if ok else " FAIL"}'
            if not ok:
                fails.append(f'{scene} {size}: hue {h} gap {wl - bg_L:+.1f} L*, {hue_gap(h, bh):.0f} deg')
        print(line)
print('  scenes without a palette keep the random hue:', len(hues), 'scene(s) checked')

print('\n2. Download budget (wired-in art: art/ui and each scene or world folder index.html names)')
for p in re.findall(r"url\((art/[^)\s]+)\)", page):  # the CSS ones are plain paths: they must exist
    if not os.path.exists(os.path.join(ROOT, p)):
        fails.append('missing file ' + p)


def folder_size(rel):
    d = os.path.join(fw.ART, rel)
    return sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(('.webp', '.glb', '.png')))


groups = {'ui': folder_size('ui') + folder_size('ui/icons'), 'ui/tiles': folder_size('ui/tiles')}  # the tiles load with the Scenes tab, not the first screen
wired = re.search(r'const TOY_DIR = .*?\{\n(.*?)\n\}\)', page, re.S)  # the scenes whose pictures put() swaps in
folders = {'2d/' + d for d in re.findall(r"(\w+): '", wired.group(1))} if wired else set()
worn = re.search(r'const MODELS = \{(.*?)\};', page, re.S)  # the 3D worlds whose models GLB puts on
folders |= {'3d/' + d for d in re.findall(r"(\w+): '", worn.group(1))} if worn else set()
for g in sorted(folders | set(re.findall(r"'((?:2d|3d)/\w+)/", page))):
    groups[g] = folder_size(g)
if "'looks/'" in page:  # the letter looks' tiles and ramps, each the first time its look is on the stage
    groups['looks'] = folder_size('looks')
page_b = os.path.getsize(PAGE)
for g in sorted(groups):
    print(f'  {g:12} {groups[g] / 1024:7.1f} KB')
art_b = sum(groups.values())
big = max((g for g in groups if g.startswith('2d/')), key=groups.get)
first = page_b + groups['ui'] + groups[big]
everything = sum(os.path.getsize(os.path.join(d, f)) for sub in ('2d', '3d', 'looks', 'ui')
                 for d, _, fs in os.walk(os.path.join(fw.ART, sub)) for f in fs if f.endswith(('.webp', '.glb', '.png')))
print(f'  art wired in {art_b / 2**20:7.2f} MB')
print(f'  first screen {first / 2**20:7.2f} MB   (page {page_b / 2**20:.2f} + ui + the heaviest scene, {big})  budget about {FIRST_MB} MB')
print(f'  all art made {everything / 2**20:7.2f} MB   (2d, 3d, looks, ui; once all is wired in)       budget about {ALL_MB} MB')
if first > FIRST_MB * 2**20 * 1.1:
    fails.append(f'first screen {first / 2**20:.2f} MB is over budget')
if everything > ALL_MB * 2**20 * 1.1:
    fails.append(f'all art {everything / 2**20:.2f} MB is over budget')

for g in sorted(g for g in groups if g[:3] in ('2d/', '3d/') or g == 'looks'):  # the copies a page opened from disk uses
    p = disk_packs.target(g)
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != disk_packs.pack(g):
        fails.append(g + '/' + os.path.basename(p) + ' is out of date: run art/tools/disk_packs.py')

print('\n' + ('FAIL\n  ' + '\n  '.join(fails) if fails else 'PASS'))
sys.exit(1 if fails else 0)
