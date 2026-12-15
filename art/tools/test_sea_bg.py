"""Design test (Under the Sea screen only): the calmer toy-look backplate and a sand tile.

blender -b --factory-startup -P art/tools/test_sea_bg.py
Writes art/2d/sea/backplate.webp (1600x1000, drawn 'cover', bottom-aligned, under the
code's animated rays, sand, seaweed and creatures) and art/2d/sea/sand-tile.webp (256 px,
seamless, used as the sand fill). Not wired into index.html."""
import os
import sys
import math
import numpy as np
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fw
from fw import Path, inflate, toy
from scenes2d.kit import blobs, tube, curve

W, H = 1600, 1000
AR = H / W
OUT = os.path.join(fw.ART, '2d', 'sea')
TMP = os.path.join(fw.ART, 'blender', '_tmp_bg.png')

# calmer water: about half the saturation of the code's #5fe6f4 / #22a0da / #124a8c
WATER = [(0, '#a9dde2'), (.45, '#66a9c4'), (1, '#356f92')]


def branch(name, x, y, s, mat, layer):
    """A soft branching coral silhouette standing on (x, y), s = height in box units."""
    arms = [((x, y), (x, y - .45 * s), (x - .05 * s, y - .7 * s)),
            ((x, y - .3 * s), (x - .25 * s, y - .5 * s), (x - .35 * s, y - .95 * s)),
            ((x, y - .35 * s), (x + .2 * s, y - .55 * s), (x + .3 * s, y - 1.0 * s)),
            ((x, y - .45 * s), (x + .05 * s, y - .8 * s), (x + .08 * s, y - 1.1 * s))]
    return [inflate(f'{name}{k}', tube(curve(*a), .09 * s, .07 * s), mat, AR, layer=layer, puff=.5)
            for k, a in enumerate(arms)]


def render_layer(objs, name):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in objs
    fw.render_to(TMP)
    return fw.load_rgba(TMP)


def main():
    fw.reset()
    fw.render_setup(W, H, samples=64, transparent=True)
    fw.ortho_camera(.5, -AR / 2, 1.0)
    fw.studio(center=(.5, 0, -AR / 2), scale=1.0)

    far_m = toy('far', '#86b6c6', rough=.55, coat=.1)
    mid_m = toy('mid', '#6a98ae', rough=.5, coat=.15)
    sponge_m = toy('sponge', '#b49ab8', rough=.5, coat=.15)
    pink_m = toy('fpink', '#c99db4', rough=.5, coat=.15)
    peach_m = toy('fpeach', '#d2aa92', rough=.5, coat=.15)

    ridge = (Path().M(-.02, .5).C(.12, .44, .26, .52, .42, .49).C(.56, .46, .7, .53, .84, .48)
             .Q(.94, .45, 1.02, .49).L(1.02, .66).L(-.02, .66).Z())
    far = [inflate('ridge', ridge, far_m, AR, layer=.3, puff=.25)]
    far += branch('far-c1', .3, .5, .1, pink_m, .25)
    far += branch('far-c2', .63, .5, .08, peach_m, .25)
    far.append(inflate('far-sp', blobs([(.45, .5, .03), (.48, .49, .025)], .46, .5), sponge_m, AR,
                       layer=.25, puff=.4))

    mid = []
    left = blobs([(.02, .57, .1), (.12, .58, .075), (.2, .6, .05)], .1, .6)
    right = blobs([(.8, .6, .055), (.89, .56, .1), (.99, .57, .08)], .9, .6)
    mid.append(inflate('rockL', left, mid_m, AR, layer=.1, puff=.35))
    mid.append(inflate('rockR', right, mid_m, AR, layer=.1, puff=.35))
    mid.append(inflate('spL', blobs([(.08, .5, .032), (.115, .49, .026), (.14, .51, .02)], .11, .51),
                       sponge_m, AR, layer=.05, puff=.45))
    mid += branch('midc', .9, .49, .12, peach_m, .05)

    far_img = render_layer(far, 'far')
    mid_img = render_layer(mid, 'mid')
    os.remove(TMP)

    bg = fw.gradient(W, H, WATER)
    # soft daylight from the surface: a wide pale glow at the top centre
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * .5) / (W * .55)) ** 2 + ((yy + H * .1) / (H * .45)) ** 2))
    bg[..., :3] = bg[..., :3] * (1 - .35 * glow[..., None]) + .35 * glow[..., None]
    wcol = bg[..., :3].copy()

    def hazed(img, k):  # push a layer toward the water colour behind it
        out = img.copy()
        out[..., :3] = img[..., :3] * (1 - k) + wcol * k
        return out

    bg = fw.over(hazed(far_img, .55), bg)
    bg = fw.over(hazed(mid_img, .3), bg)
    bg[..., 3] = 1
    fw.save_image(bg, os.path.join(OUT, 'backplate.webp'), quality=80)

    # seamless sand tile: soft mottling from whole-period waves, plus a few speckles
    n = 256
    v = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y = np.meshgrid(v, v)
    rng = np.random.default_rng(7)
    m = np.zeros((n, n))
    for _ in range(10):
        a, b = rng.integers(1, 5, 2)
        m += np.sin(a * X + b * Y + rng.uniform(0, 6.3)) / 10
    base = np.array(fw.srgb('#f0d7a6'))
    tile = np.ones((n, n, 4), np.float32)
    tile[..., :3] = base * (1 + .035 * m[..., None])
    for _ in range(70):
        cx, cy, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(1.2, 2.6)
        light = rng.random() < .5
        col = np.array(fw.srgb('#fff3d8' if light else '#d6b47e'))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                d = np.sqrt((np.arange(n)[None, :] - cx - ox) ** 2 + (np.arange(n)[:, None] - cy - oy) ** 2)
                a = np.clip(r + .5 - d, 0, 1)[..., None] * .7
                tile[..., :3] = tile[..., :3] * (1 - a) + col * a
    fw.save_image(tile, os.path.join(OUT, 'sand-tile.webp'), quality=82)
    print('wrote backplate and sand tile')


main()
