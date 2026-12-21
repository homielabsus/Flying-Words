"""Backplates and ground tiles for the 2D scenes, by DESIGN.md section 4.

blender -b --factory-startup -P art/tools/backplates.py -- sky garden ...   (no names: every scene here)
Writes art/2d/<scene>/backplate.webp (1600x1000, drawn 'cover', bottom-aligned, under everything the
code draws) and, for a scene with a TILES entry, art/2d/<scene>/ground-tile.webp (256 px, seamless,
the fill of the code's front hill). Distant pieces are toy shapes without an outline, hazed toward the
sky, inside the bottom 30% of the stage; above them there is only the gradient and soft light.
Under the Sea has its own script, test_sea_bg.py."""
import math
import os
import sys
import numpy as np
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fw
from fw import Path, inflate, toy
from scenes2d.kit import blobs, tube, curve

W, H = 1600, 1000
AR = H / W
MATS = {}


def mat(col):
    return MATS.setdefault(col, toy('bg' + col, col, rough=.5, coat=.12))


def piece(path, col, layer, puff=.35):
    return [inflate('p%d' % len(bpy.data.objects), path, mat(col), AR, layer=layer, puff=puff)]


def ridge(ys, col, layer, puff=.22):
    """A rolling hill line through heights ys (box units, y down), filled to the bottom edge."""
    n = len(ys) - 1
    p = Path().M(-.03, ys[0])
    for k in range(n):
        x0, x1 = -.03 + 1.06 * k / n, -.03 + 1.06 * (k + 1) / n
        p = p.C((x0 + x1) / 2, ys[k], (x0 + x1) / 2, ys[k + 1], x1, ys[k + 1])
    return piece(p.L(1.03, AR + .04).L(-.03, AR + .04).Z(), col, layer, puff)


def round_tree(x, y, s, col, trunk, layer):
    return (piece(tube([(x, y - .5 * s), (x, y + .1 * s)], .13 * s), trunk, layer + .01) +
            piece(blobs([(x - .22 * s, y - .5 * s, .24 * s), (x + .22 * s, y - .5 * s, .24 * s), (x, y - .74 * s, .28 * s)],
                        x, y - .58 * s), col, layer, .45))


def cloud(x, y, s, col, layer):
    return piece(blobs([(x - .32 * s, y, .15 * s), (x - .1 * s, y - .1 * s, .21 * s), (x + .15 * s, y - .07 * s, .19 * s),
                        (x + .35 * s, y + .01 * s, .13 * s)], x, y - .02 * s), col, layer, .4)


# ---------- the scenes: sky gradient, light at the top (colour, strength), far and mid pieces ----------
def sky():
    far = ridge([.475, .455, .485, .45, .48, .46], '#8fb9a6', .3)
    for x, s in [(.2, .06), (.27, .05), (.5, .05), (.63, .06), (.8, .055)]:
        far += round_tree(x, .475, s, '#83b08d', '#9a8a78', .25)
    mid = ridge([.52, .5, .53, .505, .53, .5], '#93c48f', .1)
    return dict(sky=[(0, '#9fc6de'), (.5, '#bbd6e5'), (1, '#dbe8ee')], light=('#ffffff', .25), far=far, mid=mid)


def rainbow():
    far = []
    for x, y, s in [(.1, .55, .2), (.3, .58, .17), (.5, .56, .2), (.7, .58, .17), (.9, .55, .2)]:
        far += cloud(x, y, s, '#e9d9ea', .3)
    mid = []
    for x, y, s in [(.0, .61, .24), (.2, .62, .2), (.4, .62, .22), (.6, .62, .22), (.8, .62, .2), (1., .61, .24)]:
        mid += cloud(x, y, s, '#f3e7ef', .1)
    return dict(sky=[(0, '#ecdcea'), (.5, '#eae4f2'), (1, '#dbe6f0')], light=('#ffffff', .3), far=far, mid=mid)


def candy():
    far = ridge([.47, .455, .48, .45, .475, .46], '#d8b6d2', .3)
    for x, s, c in [(.2, .035, '#e3a9bd'), (.34, .028, '#c6b2dd'), (.6, .032, '#e6c6a8'), (.78, .034, '#a9cfc4')]:
        far += piece(blobs([(x, .455, s)], x, .455), c, .25, .5)
        far += piece(tube([(x, .455), (x, .5)], .008), '#efe6ee', .26)
    mid = ridge([.51, .495, .52, .5, .515, .495], '#c9d8d2', .1)
    return dict(sky=[(0, '#f0cfe0'), (.55, '#ead3e6'), (1, '#dccbea')], light=('#ffffff', .2), far=far, mid=mid)


def garden():
    far = ridge([.46, .475, .45, .47, .455, .475], '#a7c6ad', .3)
    for x, s in [(.16, .06), (.24, .05), (.43, .055), (.7, .06), (.77, .048), (.86, .06)]:
        far += round_tree(x, .475, s, '#93bb94', '#a49380', .25)
    mid = []
    for x, y, r in [(.02, .53, .05), (.13, .54, .04), (.25, .535, .045), (.38, .54, .04), (.5, .535, .045), (.62, .54, .04),
                    (.75, .535, .045), (.87, .54, .04), (.98, .53, .05)]:
        mid += piece(blobs([(x - r * .6, y, r * .7), (x + r * .6, y, r * .7), (x, y - r * .4, r * .8)], x, y - r * .1), '#9bc890', .1, .4)
    return dict(sky=[(0, '#aacfe0'), (.55, '#c6dee6'), (1, '#efe4e2')], light=('#fff8e4', .3), far=far, mid=mid)


def pine(x, y, s, col, layer):
    out = []
    for k, (dy, hw) in enumerate([(0, .3), (-.28, .24), (-.54, .17)]):
        t = Path().M(x - hw * s, y + dy * s).Q(x, y + (dy + .07) * s, x + hw * s, y + dy * s).L(x + .02 * s, y + (dy - .42) * s).L(x - .02 * s, y + (dy - .42) * s).Z()
        out += piece(t, col, layer - .01 * k, .4)
    return out


def box(x, y, w, h, col, layer, r=.25):
    """A rounded block standing on y."""
    r *= min(w, h)
    return piece(Path().M(x + r, y - h).L(x + w - r, y - h).Q(x + w, y - h, x + w, y - h + r).L(x + w, y).L(x, y)
                 .L(x, y - h + r).Q(x, y - h, x + r, y - h).Z(), col, layer, .35)


def dino():
    far = ridge([.5, .455, .5, .45, .505, .46, .5], '#c3a3ae', .3)
    mid = []
    for x, y, r in [(.03, .52, .045), (.12, .535, .035), (.24, .53, .04), (.36, .54, .035), (.48, .535, .04), (.6, .54, .035), (.93, .53, .045)]:
        mid += piece(blobs([(x - r * .6, y, r * .7), (x + r * .6, y, r * .7), (x, y - r * .5, r * .85)], x, y - r * .1), '#a9bf86', .1, .4)
    return dict(sky=[(0, '#dfc9a8'), (.55, '#e4d8c2'), (1, '#dfe1cc')], light=('#fff8e4', .3), far=far, mid=mid)


def safari():
    far = ridge([.395, .375, .4, .37, .395, .38], '#cdaea6', .3, .15)
    return dict(sky=[(0, '#d6b394'), (.4, '#dfc9aa'), (1, '#e8dec6')], light=('#fff4d8', .25), far=far)


def snow():
    far = ridge([.49, .44, .485, .445, .49, .44, .485], '#c3d2e2', .3)
    mid = []
    for x, s in [(.05, .1), (.16, .085), (.24, .1), (.47, .085), (.55, .1), (.8, .09), (.9, .1), (.97, .085)]:
        mid += pine(x, .52, s, '#9fbcc0', .1)
    return dict(sky=[(0, '#abc6e0'), (.55, '#c8d9e8'), (1, '#e6edf3')], light=('#ffffff', .25), far=far, mid=mid)


def train():
    far = ridge([.405, .385, .41, .38, .4, .39], '#9fc0b8', .3, .15)
    return dict(sky=[(0, '#a6cbe0'), (.5, '#c0dbe6'), (1, '#e0ebee')], light=('#ffffff', .25), far=far)


def space():
    far = piece(fw.circle(.3, .57, .05), '#8d7fc0', .3, .6) + piece(fw.circle(.7, .55, .035), '#6f9fb8', .3, .6)
    far += piece(fw.circle(.55, .6, .022), '#b98aa8', .3, .6)
    return dict(sky=[(0, '#2d2757'), (.5, '#201c42'), (1, '#171531')], light=('#5b4a94', .35), far=far)


def spooky():
    far = ridge([.45, .465, .44, .46, .445, .465], '#4d3d72', .3)
    for x, s in [(.1, .07), (.17, .055), (.42, .06), (.5, .075), (.57, .055), (.72, .07), (.8, .055)]:
        far += pine(x, .465, s, '#43356a', .25)
    return dict(sky=[(0, '#1e1838'), (.45, '#382b5a'), (.78, '#5c4270'), (1, '#5c4270')], light=('#54478a', .2), far=far)


def sunset():
    far = ridge([.425, .405, .425, .41, .428, .4, .425], '#7a5478', .3, .15)
    return dict(sky=[(0, '#43345f'), (.35, '#6e4c74'), (.58, '#97657a'), (.68, '#bd8a7c'), (1, '#bd8a7c')], light=('#6a5490', .2), far=far)


def party():
    far = []
    cols = ['#b98ab8', '#8f86c4', '#86a9c0', '#c29a8e', '#9ab08e']
    for k in range(13):
        far += piece(blobs([(.02 + k * .08, .565 + .02 * math.sin(k * 2.1), .042)], .02 + k * .08, .565), cols[k % 5], .3 + .01 * (k % 3), .6)
    mid = []
    for k, (x, w, h) in enumerate([(.0, .09, .05), (.16, .08, .065), (.31, .1, .045), (.47, .08, .06), (.62, .1, .05), (.78, .08, .065), (.91, .1, .05)]):
        mid += box(x, .66, w, h + .03, cols[(k + 2) % 5], .1)
        mid += box(x + w * .42, .66, w * .16, h + .032, '#d9c7dc', .06, .1)
    return dict(sky=[(0, '#4a3b78'), (.55, '#6d4b84'), (1, '#8f5f82')], light=('#7f6bb0', .25), far=far, mid=mid)


def pirate():
    far = []
    for x, s in [(.08, .16), (.26, .12), (.46, .15), (.62, .11)]:
        far += cloud(x, .385, s, '#eee6da', .3)
    return dict(sky=[(0, '#a5cddb'), (.4, '#c2dfe4'), (.62, '#efe5d0'), (1, '#efe5d0')], light=('#ffffff', .25), far=far)


def magic():
    far = ridge([.47, .45, .48, .455, .475, .45], '#5f5096', .3)
    for x, h in [(.08, .07), (.13, .05), (.86, .06), (.91, .08)]:
        far += box(x - .012, .47, .024, h, '#7d6db0', .27)
        far += piece(Path().M(x - .018, .47 - h).L(x + .018, .47 - h).L(x + .002, .43 - h).L(x - .002, .43 - h).Z(), '#6a7ac0', .26, .4)
    mid = ridge([.53, .51, .54, .515, .535, .51], '#4f4286', .1)
    return dict(sky=[(0, '#29234f'), (.5, '#43366f'), (1, '#6b5290')], light=('#5b4d98', .25), far=far, mid=mid)


def cinema():
    far = []
    for k, (x, w, h) in enumerate([(.1, .07, .08), (.18, .06, .05), (.25, .08, .1), (.34, .06, .06), (.41, .08, .085), (.5, .06, .05), (.57, .08, .1),
                                   (.66, .06, .065), (.73, .08, .08), (.82, .07, .055)]):
        far += box(x, .6, w, h + .04, ['#5b4f94', '#4d5a94', '#6b4f8a'][k % 3], .3)
    return dict(sky=[(0, '#1d1a3a'), (.45, '#2f2959'), (1, '#1a1733')], light=('#3a3270', .15), far=far)


SCENES = {f.__name__: f for f in (sky, rainbow, candy, garden, dino, safari, snow, train, space, spooky, sunset, party, pirate, magic, cinema)}
# ground tiles: base colour, light and dark marks, kind of mark
TILES = dict(pirate=('#f0d7a6', '#fff3d8', '#d6b47e', 'dots'), sky=('#7cc65c', '#a6e07e', '#57a83f', 'blades'), garden=('#7cc65c', '#a6e07e', '#57a83f', 'blades'),
             train=('#7cc65c', '#a6e07e', '#57a83f', 'blades'), dino=('#86c064', '#aede86', '#5fa046', 'blades'),
             safari=('#bdb75c', '#dcd689', '#97913f', 'blades'), candy=('#f3b3d0', '#ffe0ee', '#d98bb2', 'dots'),
             snow=('#eaf0f7', '#ffffff', '#cbd9ea', 'dots'), spooky=('#2f2450', '#4a3b74', '#1f1738', 'dots'),
             magic=('#5b4a98', '#8171c0', '#453780', 'dots'), cinema=('#a56c42', '#c48a5c', '#835030', 'planks'))


def render_layer(objs, tmp):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in objs
    fw.render_to(tmp)
    return fw.load_rgba(tmp)


def backplate(name):
    fw.reset(); MATS.clear()
    fw.render_setup(W, H, samples=24, transparent=True)
    fw.ortho_camera(.5, -AR / 2, 1.0)
    fw.studio(center=(.5, 0, -AR / 2), scale=1.0)
    s = SCENES[name]()
    tmp = os.path.join(fw.ART, 'blender', '_tmp_bg_%s.png' % name)
    layers = [(render_layer(s[k], tmp), haze) for k, haze in (('far', .55), ('mid', .3)) if s.get(k)]
    if os.path.exists(tmp):
        os.remove(tmp)
    bg = fw.gradient(W, H, s['sky'])
    yy, xx = np.mgrid[0:H, 0:W]
    col, a = s['light']
    g = a * np.exp(-(((xx - W * .5) / (W * .55)) ** 2 + ((yy + H * .1) / (H * .45)) ** 2))[..., None]
    bg[..., :3] = bg[..., :3] * (1 - g) + np.array(fw.srgb(col)) * g
    air = bg[..., :3].copy()
    for img, k in layers:  # push a distant layer toward the sky behind it
        img = img.copy()
        img[..., :3] = img[..., :3] * (1 - k) + air * k
        bg = fw.over(img, bg)
    bg[..., 3] = 1
    out = os.path.join(fw.ART, '2d', name, 'backplate.webp')
    fw.save_image(bg, out, quality=80)
    print('wrote', name, 'backplate', os.path.getsize(out) // 1024, 'KB')


def tile(name):
    """Seamless: soft mottling from whole-period waves, plus small marks wrapped at the edges."""
    base, light, dark, kind = TILES[name]
    n = 256
    v = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y = np.meshgrid(v, v)
    rng = np.random.default_rng(7)
    m = np.zeros((n, n))
    for _ in range(10):
        a, b = rng.integers(1, 5, 2)
        m += np.sin(a * X + b * Y + rng.uniform(0, 6.3)) / 10
    im = np.ones((n, n, 4), np.float32)
    im[..., :3] = np.array(fw.srgb(base)) * (1 + .035 * m[..., None])
    gx, gy = np.arange(n)[None, :], np.arange(n)[:, None]

    def mark(d, r, col, al):
        nonlocal im
        a = np.clip(r + .5 - d, 0, 1)[..., None] * al
        im[..., :3] = im[..., :3] * (1 - a) + np.array(fw.srgb(col)) * a

    if kind == 'planks':  # four boards, each a shade apart, with dark seams
        for k, sh in enumerate((1, .94, 1.03, .97)):
            im[64 * k:64 * k + 64, :, :3] *= sh
            im[64 * k:64 * k + 3, :, :3] = np.array(fw.srgb(dark))
    for k in range(46 if kind == 'blades' else 70):
        cx, cy, col = rng.uniform(0, n), rng.uniform(0, n), light if rng.random() < .5 else dark
        ln, lean, r = rng.uniform(9, 16), rng.uniform(-4, 4), rng.uniform(1.2, 2.6)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                x, y = gx - cx - ox, gy - cy - oy
                if kind == 'blades':  # a short tapering stroke standing up
                    q = np.clip(-y / ln, 0, 1)
                    mark(np.hypot(x - lean * q * q, y + ln * q), 1.7 * (1 - .75 * q), col, .6)
                else:
                    mark(np.hypot(x, y), r, col, .7)
    out = os.path.join(fw.ART, '2d', name, 'ground-tile.webp')
    fw.save_image(im, out, quality=82)
    print('wrote', name, 'tile', os.path.getsize(out) // 1024, 'KB')


names = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(SCENES)
for nm in names:
    backplate(nm)
    if nm in TILES:
        tile(nm)
