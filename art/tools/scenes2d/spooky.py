"""Spooky Night: ghosts, haunted house, pumpkin, cat, bat (+ wing), spooky tree, night cloud
(GHOST, HAUNT, PUMPKIN, CAT, BAT, BAT_WING, SPOOKY_TREE, CLOUD). The moon is magic's.
The bat and the tree are drawn by code today: these are new models for the page to adopt.
Everything stays cute: round faces, warm windows, no fangs."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, blobs, tube, curve, part, sprite, on, mix
from scenes2d import common

SCENE = 'spooky'


def poly(pts):
    p = Path()
    p.subs.append(list(pts))
    return p


def ghost(v, coll):
    ar = 1.15
    hem = Path().M(.12, 1.0).L(.12, .5).C(.12, .02, .88, .02, .88, .5).L(.88, 1.0)
    for k in range(4):  # a wavy hem
        x0 = .88 - k * .19
        hem.Q(x0 - .05, 1.06, x0 - .095, 1.0).Q(x0 - .14, .92, x0 - .19, 1.0)
    P = Paint(512, ar, bg='#eef0ff')
    P.fill(Path().ellipse(.42, .3, .3, .22), '#ffffff', soft=.2)
    P.fill(Path().ellipse(.5, .96, .4, .14), '#c4c9f2', soft=.14)
    if v == 'boo':
        P.fill(Path().ellipse(.5, .55, .055, .07), '#3b2a5a')
        P.fill(Path().ellipse(.5, .58, .035, .03), '#ff7aa0')
        for d in (-1, 1):
            P.fill(Path().ellipse(.5 + d * .17, .5, .04, .025), '#ffa8c8', .7)
    else:
        face_decal(P, .5, .46, .1, cheek='#ffa8c8')
    body = part(f'ghost-{v}', hem.Z(), None, ar, coll, puff=.6, mat=toy(f'ghost-{v}-m', '#eef0ff', rough=.35, coat=.4,
                                                                         image=P.image(f'ghost-{v}-d')))
    for d in (-1, 1):
        part(f'ghost-{v}-arm{d}', Path().ellipse(.5 + d * .4, .62, .07, .1, d * .4), '#e4e7ff', ar, coll, layer=.02, puff=.4)
    eyes(body, .5, .42, .1, coll, r=.06)


def haunt(coll):
    ar = 1.15
    wall, wall2, roof, glow = '#4a3780', '#3a2a6a', '#2a1d55', '#ffcf5a'
    W = Paint(1024, ar, bg=wall)
    for y in [.5 + k * .06 for k in range(12)]:
        W.stroke(Path().M(0, y).L(1, y), .006, wall2, .8, closed=False)
    W.fill(Path().ellipse(.4, .6, .3, .1), '#5e4a9a', .6, soft=.12)
    for x, y, w, h in ((.36, .74, .11, .15), (.64, .74, .11, .15), (.175, .52, .09, .13), (.175, .8, .09, .13)):
        W.fill(Path().M(x, y + h).L(x, y + h * .35).Q(x, y, x + w / 2, y).Q(x + w, y, x + w, y + h * .35).L(x + w, y + h).Z(), glow)
        W.stroke(Path().M(x + w / 2, y + .01).L(x + w / 2, y + h), .01, wall2, closed=False)
        W.stroke(Path().M(x, y + h * .55).L(x + w, y + h * .55), .01, wall2, closed=False)
    W.fill(Path().ellipse(.56, .52, .04, .04), glow)
    walls = toy('haunt-walls', wall, rough=.55, image=W.image('haunt-walls-d'))
    R = Paint(512, ar, bg=roof)
    for y in [.1 + k * .05 for k in range(12)]:
        R.stroke(Path().M(0, y).Q(.5, y + .015, 1, y), .008, '#1a1040', .8, closed=False)
    roofs = toy('haunt-roof', roof, rough=.5, image=R.image('haunt-roof-d'))
    inflate('haunt-chimney', poly([(.68, .38), (.75, .38), (.75, .6), (.68, .6)]), toy('chimney', '#5a3a6a'), ar, layer=.05,
            puff=.25, coll=coll)
    inflate('haunt-tower', poly([(.12, .42), (.32, .42), (.32, 1.15), (.12, 1.15)]), walls, ar, layer=.03, puff=.3, flat=.02,
            coll=coll)
    inflate('haunt-tower-roof', Path().M(.07, .45).Q(.16, .3, .22, .06).Q(.28, .3, .37, .45).Q(.22, .48, .07, .45).Z(), roofs,
            ar, layer=.01, puff=.3, coll=coll)
    body = inflate('haunt', poly([(.3, .62), (.82, .62), (.82, 1.15), (.3, 1.15)]), walls, ar, layer=.0, puff=.3, flat=.02,
                   coll=coll)
    inflate('haunt-roof', Path().M(.25, .66).L(.56, .33).L(.87, .66).Q(.56, .69, .25, .66).Z(), roofs, ar, layer=-.02,
            puff=.3, coll=coll)
    part('haunt-door', Path().M(.49, 1.15).L(.49, 1.04).Q(.49, .98, .56, .98).Q(.63, .98, .63, 1.04).L(.63, 1.15).Z(),
         '#2a1830', ar, coll, layer=on(body, .56, 1.06) - .008, puff=.12)
    ball('haunt-knob', (.605, on(body, .6, 1.08) - .02, -1.08), .01, toy('knob', '#ffcf5a', rough=.3), coll)


def pumpkin(coll):
    ar = .9
    P = Paint(512, ar, bg='#f0700e')
    P.fill(Path().ellipse(.42, .38, .26, .16), '#ffb35c', soft=.16)
    P.fill(Path().ellipse(.5, .8, .36, .08), '#c8500a', .8, soft=.08)
    mats = toy('pumpkin-m', '#f0700e', rough=.45, image=P.image('pumpkin-d'))
    for i, (x, rx, layer) in enumerate([(.24, .2, .04), (.76, .2, .04), (.38, .2, .02), (.62, .2, .02)]):
        inflate(f'pumpkin-rib{i}', Path().ellipse(x, .53, rx, .29), mats, ar, layer=layer, puff=.6, coll=coll)
    F = Paint(512, ar, bg='#f0700e')
    F.fill(Path().ellipse(.46, .38, .1, .14), '#ffb35c', soft=.12)
    face_decal(F, .5, .6, .09, ink='#5a2400', cheek='#ff4d5a')
    front = inflate('pumpkin', Path().ellipse(.5, .53, .17, .3), toy('pumpkin-f', '#f0700e', rough=.45, image=F.image('pumpkin-fd')),
                    ar, layer=0.0, puff=.6, coll=coll)
    part('pumpkin-stem', Path().M(.47, .27).L(.47, .13).Q(.5, .06, .6, .08).Q(.56, .13, .54, .27).Z(), '#4c9a3a', ar, coll,
         layer=.03, puff=.35, rough=.5)
    part('pumpkin-leaf', Path().M(.54, .17).Q(.66, .09, .76, .17).Q(.66, .23, .54, .17).Z(), '#6cc24a', ar, coll, layer=.02,
         puff=.3)
    eyes(front, .5, .56, .09, coll, r=.055)


def cat(coll):
    ar = 1.0
    fur, lt = '#3b3170', '#5e4f9e'
    P = Paint(512, ar, bg=fur)
    P.fill(Path().ellipse(.5, .62, .09, .1), '#8a7cc8', soft=.06)
    for x in (.43, .57):  # front legs and paws
        P.fill(Path().M(x - .04, .66).L(x + .04, .66).L(x + .04, .93).Q(x, .97, x - .04, .93).Z(), lt)
        P.fill(Path().ellipse(x, .93, .05, .03), '#7a6cb8')
    P.fill(Path().ellipse(.3, .84, .06, .1), lt, .8, soft=.04)
    P.fill(Path().ellipse(.7, .84, .06, .1), lt, .8, soft=.04)
    body = part('cat-body', Path().M(.5, .48).C(.66, .48, .72, .7, .72, .86).Q(.72, .96, .62, .96).L(.38, .96)
                .Q(.28, .96, .28, .86).C(.28, .7, .34, .48, .5, .48).Z(), None, ar, coll, layer=.02, puff=.55,
                mat=toy('cat-m', fur, rough=.45, image=P.image('cat-d')))
    H = Paint(512, ar, bg=fur)
    H.fill(Path().ellipse(.46, .3, .1, .07), lt, soft=.08)
    for d in (-1, 1):
        H.fill(Path().ellipse(.5 + d * .07, .37, .045, .05), '#ffd23f')
        H.fill(Path().ellipse(.5 + d * .07, .375, .015, .04), '#1a1030')
        H.fill(Path().ellipse(.5 + d * .07 - .012, .355, .01, .01), '#ffffff')
        H.fill(Path().ellipse(.5 + d * .12, .45, .03, .016), '#ff8ab0', .7)
        for k in (-1, 1):
            H.stroke(Path().M(.5 + d * .09, .45 + k * .01).L(.5 + d * .2, .44 + k * .03), .005, '#9a8ac8', .8, closed=False)
    H.fill(Path().M(.485, .425).L(.515, .425).L(.5, .44).Z(), '#ff8ab0')
    H.stroke(Path().M(.47, .46).Q(.485, .475, .5, .455).Q(.515, .475, .53, .46), .007, '#9a8ac8', closed=False)
    for d in (-1, 1):
        E = Paint(256, ar, bg=fur)
        E.fill(Path().ellipse(.5 + d * .1, .24, .03, .06, d * -.4), '#ff8ab0', .8)
        part(f'cat-ear{d}', Path().M(.5 + d * .04, .28).L(.5 + d * .17, .12).L(.5 + d * .16, .34).Z(), None, ar, coll, layer=.03,
             puff=.35, mat=toy(f'cat-ear-m{d}', fur, rough=.45, image=E.image(f'cat-ear-d{d}')))
    part('cat', Path().ellipse(.5, .38, .17, .17), None, ar, coll, puff=.6, mat=toy('cat-h', fur, rough=.45, image=H.image('cat-hd')))


def bat(coll):
    ar = 1.2
    fur = '#5b3f9a'
    P = Paint(512, ar, bg=fur)
    P.fill(Path().ellipse(.45, .4, .18, .16), '#7a5cc0', soft=.12)
    P.fill(Path().ellipse(.5, .8, .16, .2), '#8a6cc8', .8, soft=.1)
    face_decal(P, .5, .5, .07, ink='#1a1030', cheek='#ff8ab0')
    for d in (-1, 1):
        E = Paint(256, ar, bg=fur)
        E.fill(Path().ellipse(.5 + d * .17, .2, .03, .07, d * -.3), '#ff8ab0', .8)
        part(f'bat-ear{d}', Path().M(.5 + d * .08, .3).L(.5 + d * .24, .06).L(.5 + d * .26, .36).Z(), None, ar, coll, layer=.03,
             puff=.35, mat=toy(f'bat-ear-m{d}', fur, image=E.image(f'bat-ear-d{d}')))
        part(f'bat-foot{d}', Path().ellipse(.5 + d * .08, 1.08, .045, .03), '#3a2a6a', ar, coll, layer=.02, puff=.3)
    body = part('bat', Path().M(.5, .18).C(.82, .18, .84, .6, .78, .8).C(.72, 1.06, .28, 1.06, .22, .8).C(.16, .6, .18, .18, .5, .18).Z(),
                None, ar, coll, puff=.65, mat=toy('bat-m', fur, image=P.image('bat-d')))
    eyes(body, .5, .47, .07, coll, r=.05)


def bat_wing(coll):
    ar = .85
    tips = [(.96, .36), (.68, .7), (.38, .8), (.06, .5)]
    P = Paint(512, ar, bg='#5b3f9a')
    P.fill(Path().ellipse(.45, .12, .5, .14), '#7a5cc0', soft=.14)
    for x, y in tips:
        P.stroke(Path().M(.03, .2).Q((.03 + x) / 2, (.2 + y) / 2 - .08, x, y), .014, '#3a2a6a', .8, closed=False)
    edge = Path().M(.02, .14).Q(.45, -.02, .98, .06).L(*tips[0])
    for (x0, y0), (x1, y1) in zip(tips, tips[1:]):  # scallops bow in between the fingertips
        edge.Q((x0 + x1) / 2, (y0 + y1) / 2 - .12, x1, y1)
    edge.Q(0, .3, .02, .14)
    part('bat-wing', edge.Z(), None, ar, coll, puff=.25, mat=toy('bat-wing-m', '#5b3f9a', image=P.image('bat-wing-d')))


def bat_parts():
    base = dict(name='bat-wing', model='BAT_WING', file='2d/spooky/bat-wing.webp', ar=.85, anchor=[.02, .235], size=1.6,
                behind=True, fit=False, moves='flaps by sy', build=bat_wing)
    return [dict(base, at=[.2, -.08]), dict(base, at=[-.2, -.08], sx=-1)]


def spooky_tree(coll):
    ar = 1.05
    P = Paint(512, ar, bg='#3d2b5e')
    P.fill(Path().ellipse(.42, .5, .2, .5), '#55407e', soft=.2)
    mat = toy('stree-m', '#3d2b5e', rough=.55, image=P.image('stree-d'))
    branches = [([(.5, 1.05), (.5, .78), (.47, .55), (.5, .3), (.48, .04)], .1, .03),
                ([(.48, .62), (.36, .5), (.22, .44), (.1, .32)], .05, .02),
                ([(.5, .52), (.64, .42), (.78, .38), (.9, .26)], .05, .02),
                ([(.49, .38), (.38, .26), (.3, .14)], .04, .018),
                ([(.5, .32), (.62, .2), (.66, .1)], .035, .016),
                ([(.22, .44), (.18, .54), (.08, .58)], .03, .014),
                ([(.78, .38), (.86, .46), (.94, .46)], .03, .014)]
    for i, (pts, w0, w1) in enumerate(branches):
        inflate(f'stree-b{i}', tube(pts, w0, w1), mat, ar, layer=.005 * i, puff=.35, coll=coll)
    part('stree-hollow', Path().ellipse(.5, .82, .03, .045), '#1a1030', ar, coll, layer=-.04, puff=.1)


def sprites():
    out = [sprite(SCENE, 'GHOST', f'ghost-{v}', 1.15, lambda c, v=v: ghost(v, c), variant=v) for v in ('smile', 'boo')]
    out += [sprite(SCENE, 'HAUNT', 'haunt', 1.15, haunt, anchor=(.5, 1), px=1024, ground=True),
            sprite(SCENE, 'PUMPKIN', 'pumpkin', .9, pumpkin, anchor=(.5, .96), ground=True),
            sprite(SCENE, 'CAT', 'cat', 1, cat, anchor=(.5, .96), ground=True),
            sprite(SCENE, 'BAT', 'bat', 1.2, bat, parts=bat_parts()),
            sprite(SCENE, 'SPOOKY_TREE', 'spooky-tree', 1.05, spooky_tree, anchor=(.5, 1), ground=True),
            sprite(SCENE, 'CLOUD', 'cloud-night', .62, lambda c: common.cloud('night', c), variant='night')]
    return out
