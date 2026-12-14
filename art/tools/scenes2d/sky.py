"""Sunny Sky: sun (rays + face), clouds, hot-air balloon, birds (+ wing), trees.
Layouts follow the models in index.html (SUN_RAYS, SUN_FACE, CLOUD, BALLOON_HOT,
BIRD, BIRD_WING, TREE)."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eyes, face_decal, tube, curve, part, sprite, on
from scenes2d import common

SCENE = 'sky'


def sun_rays(coll):
    P = Paint(1024, 1, bg='#ffe98a')
    P.fill(Path().ellipse(.5, .5, .36, .36), '#ffc93c', soft=.1)
    mat = toy('rays-m', '#ffd23f', rough=.4, image=P.image('rays-decal'))
    for k in range(14):
        a = k / 14 * 2 * math.pi
        L = .44 if k % 2 else .485
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(25):  # a soft rounded spike from r .25 to L
            t = i / 24
            w = .065 * (1 - t) ** .7 + .012
            pts.append((.25 + (L - .25) * t, -w))
        pts += [(x, -y) for x, y in reversed(pts)]
        p = Path()
        p.subs.append([(.5 + x * ca - y * sa, .5 + x * sa + y * ca) for x, y in pts])
        inflate(f'ray{k}', p, mat, 1, puff=.3, coll=coll)


def sun_face(coll):
    P = Paint(1024, 1, bg='#ffb52e')
    P.fill(Path().ellipse(.5, .5, .4, .4), '#ffe066', soft=.14)
    P.fill(Path().ellipse(.42, .38, .2, .18), '#fff6c8', .9, soft=.16)
    face_decal(P, .5, .5, .1, ink='#7a3e00', cheek='#ff785a')
    body = part('sun-face', Path().ellipse(.5, .5, .44, .44), None, 1, coll, puff=.55,
                mat=toy('sun-m', '#ffd23f', rough=.4, emit='#ffb52e', emit_strength=.25, image=P.image('sun-decal')))
    eyes(body, .5, .46, .11, coll, r=.075)


def hot_air(coll):
    ar = 1.4
    env = (Path().M(.5, .03).C(.97, .03, .99, .5, .74, .78).L(.62, .89).L(.38, .89).L(.26, .78)
           .C(.01, .5, .03, .03, .5, .03))
    cols = ['#ff4d6d', '#ffd23f', '#3cb4ff', '#4cd964', '#b45cff', '#ff9f1c', '#ff4d6d']
    P = Paint(1024, ar, bg=cols[0])
    for k in range(7):
        P.fill(Path().M(.5, -.1).L(-.25 + k * .21, 1).L(-.04 + k * .21, 1).Z(), cols[k])
    part('hot-air-envelope', env, None, ar, coll, puff=.6, mat=toy('hot-air-m', '#ffffff', image=P.image('hot-air-decal')))
    part('hot-air-band', Path().M(.36, .875).L(.64, .875).Q(.66, .9, .64, .93).L(.36, .93).Q(.34, .9, .36, .875).Z(),
         '#ffd23f', ar, coll, layer=-.02, puff=.3)
    rope = toy('rope', '#c08a52', rough=.6)
    for a, b in ((.375, .4), (.625, .6)):
        inflate(f'hot-air-rope{a}', tube([(a, .92), (b, 1.13)], .032), rope, ar, layer=.02, puff=.2, coll=coll)
    W = Paint(512, ar, bg='#c98a4e')
    for y in (1.19, 1.25, 1.31):
        W.stroke(Path().M(.3, y).L(.7, y), .012, '#8a5428', .7, closed=False)
    part('hot-air-basket', Path().M(.38, 1.13).L(.62, 1.13).L(.6, 1.34).Q(.5, 1.38, .4, 1.34).Z(), None, ar, coll,
         puff=.35, mat=toy('basket-m', '#c98a4e', rough=.55, image=W.image('basket-decal')))
    part('hot-air-rim', Path().M(.36, 1.11).L(.64, 1.11).Q(.66, 1.14, .64, 1.16).L(.36, 1.16).Q(.34, 1.14, .36, 1.11).Z(),
         '#9a5c2a', ar, coll, layer=-.03, puff=.3)


def sprites():
    out = [
        sprite(SCENE, 'SUN_RAYS', 'sun-rays', 1, sun_rays, px=1024),
        sprite(SCENE, 'SUN_FACE', 'sun-face', 1, sun_face, px=1024),
        sprite(SCENE, 'BALLOON_HOT', 'hot-air', 1.4, hot_air),
    ]
    for v in ('day', 'day-face'):
        out.append(sprite(SCENE, 'CLOUD', f'cloud-{v}', .62, lambda c, v=v: common.cloud(v, c), variant=v))
    for v in ('blue', 'red'):
        out.append(sprite(SCENE, 'BIRD', f'bird-{v}', .8, lambda c, v=v: common.bird(v, c), variant=v, faces='right',
                          parts=common.bird_parts(SCENE, v)))
    for v in ('green', 'deep'):
        out.append(sprite(SCENE, 'TREE', f'tree-{v}', 1.25, lambda c, v=v: common.tree(v, c), anchor=(.5, 1),
                          variant=v, ground=True))
    return out
