"""Rainbow: hearts (pink, red, purple) and the pink clouds (HEART, CLOUD).
Hearts are drawn many at once, so they stay simple: a puffy heart with a shine."""
import math
import fw
from fw import Path, toy, Paint
from scenes2d.kit import part, sprite
from scenes2d import common

SCENE = 'rainbow'
HEART = {'pink': ('#ffc2e2', '#ff4fa3'), 'red': ('#ffb0b8', '#ff3b5c'), 'purple': ('#e2c8ff', '#9b5cff')}


def heart_path(cx, cy, r, n=240):
    pts = []
    for i in range(n):
        t = i / n * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 16 * r, cy - (y + 2) / 16 * r))
    p = Path()
    p.subs.append(pts)
    return p


def heart(v, coll):
    ar = .92
    a, b = HEART[v]
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.36, .3, .22, .2), a, soft=.14)
    P.fill(Path().ellipse(.31, .27, .075, .035, -.6), '#ffffff', .9, soft=.015)
    part(f'heart-{v}', heart_path(.5, .48, .42), None, ar, coll, puff=.6,
         mat=toy(f'heart-{v}-m', b, rough=.35, coat=.5, image=P.image(f'heart-{v}-decal')))


def sprites():
    out = [sprite(SCENE, 'HEART', f'heart-{v}', .92, lambda c, v=v: heart(v, c), px=256, variant=v) for v in HEART]
    for v in ('pink', 'pink-face'):
        out.append(sprite(SCENE, 'CLOUD', f'cloud-{v}', .62, lambda c, v=v: common.cloud(v, c), variant=v))
    return out
