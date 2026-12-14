"""Party: balloons, bunting flags, gifts (BALLOON, FLAG, GIFT). Balloon strings and
the bunting line stay in code."""
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import tube, part, sprite, on

SCENE = 'party'
BALLOON = {'red': ('#ff9aa8', '#ff3b5c', '#a3123b'), 'yellow': ('#fff3a0', '#ffc21a', '#a87a00'),
           'blue': ('#a8dcff', '#2b8bff', '#13508a'), 'green': ('#b6f0a0', '#3fbf4a', '#1f7a2a'),
           'orange': ('#ffd0a0', '#ff8a1a', '#a84a00'), 'pink': ('#ffd1ea', '#ff5fb5', '#a3125f'),
           'purple': ('#e2c8ff', '#9b5cff', '#5b21b6')}
FLAG = {k: BALLOON[k] for k in ('red', 'yellow', 'blue', 'green', 'pink')}
FLAG['white'] = ('#ffffff', '#efe6ff', '#9a8ac0')
GIFT = {'pink': ('#ffc2e2', '#ff5fb5', '#a3125f', '#ffd23f'), 'blue': ('#a8dcff', '#2b8bff', '#13508a', '#ff5fb5'),
        'green': ('#b6f0a0', '#3fbf4a', '#1f7a2a', '#ff3b5c'), 'purple': ('#e2c8ff', '#9b5cff', '#5b21b6', '#ffd23f')}


def balloon(v, coll):
    ar = 1.3
    a, b, e = BALLOON[v]
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.4, .34, .26, .26), a, soft=.2)
    P.fill(Path().ellipse(.62, .82, .3, .2), e, .5, soft=.16)
    P.fill(Path().ellipse(.33, .28, .06, .1, -.5), '#ffffff', .9, soft=.03)
    part(f'balloon-{v}', Path().M(.5, 1).C(.1, .9, .02, .5, .1, .3).C(.2, .02, .8, .02, .9, .3).C(.98, .5, .9, .9, .5, 1).Z(),
         None, ar, coll, puff=.8, mat=toy(f'balloon-{v}-m', b, rough=.2, coat=.8, image=P.image(f'balloon-{v}-d')))
    part(f'balloon-{v}-knot', Path().M(.44, 1.07).L(.5, .97).L(.56, 1.07).Q(.5, 1.09, .44, 1.07).Z(), e, ar, coll,
         layer=.01, puff=.3, rough=.3)


def flag(v, coll):
    ar = 1.1
    a, b, e = FLAG[v]
    P = Paint(256, ar, bg=b)
    P.fill(Path().M(.06, .05).L(.94, .05).L(.5, .5).Z(), a, .8, soft=.1)
    for k in range(8):  # stitching
        t0, t1 = k / 8 + .02, k / 8 + .07
        for (x0, y0), (x1, y1) in (((.16, .12), (.5, .86)), ((.84, .12), (.5, .86))):
            P.stroke(Path().M(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0).L(x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1),
                     .014, '#ffffff', .8, closed=False)
    P.fill(Path().ellipse(.5, .36, .07, .07), '#ffffff' if v != 'white' else '#ff8cc6')
    part(f'flag-{v}', Path().M(.06, .05).L(.94, .05).Q(.72, .5, .5, 1).Q(.28, .5, .06, .05).Z(), None, ar, coll, puff=.3,
         mat=toy(f'flag-{v}-m', b, rough=.5, image=P.image(f'flag-{v}-d')))


def gift(v, coll):
    ar = 1.05
    a, b, e, rib = GIFT[v]
    rm = toy(f'ribbon-{v}', rib, rough=.3, coat=.5)
    for d in (-1, 1):  # bow loops
        part(f'gift-{v}-loop{d}', Path().M(.5, .32).C(.5 + d * .2, .02, .5 + d * .4, .1, .5 + d * .34, .26)
             .C(.5 + d * .3, .34, .5 + d * .1, .34, .5, .32).Z(), None, ar, coll, layer=.03, puff=.4, mat=rm)
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.36, .62, .2, .16), a, soft=.14)
    for x, y in ((.24, .62), (.72, .6), (.3, .88), (.7, .9), (.24, .76), (.76, .78)):
        P.fill(Path().ellipse(x, y, .035, .035), '#ffffff', .85)
    P.fill(Path().M(.44, 0).L(.56, 0).L(.56, 1.1).L(.44, 1.1).Z(), rib)
    box = part(f'gift-{v}', Path().M(.12, .45).L(.88, .45).L(.88, 1.02).L(.12, 1.02).Z(), None, ar, coll, puff=.35, flat=.02,
               mat=toy(f'gift-{v}-m', b, image=P.image(f'gift-{v}-d')))
    L = Paint(512, ar, bg=b)
    L.fill(Path().ellipse(.4, .36, .3, .05), a, soft=.06)
    L.fill(Path().M(.44, 0).L(.56, 0).L(.56, 1.1).L(.44, 1.1).Z(), rib)
    part(f'gift-{v}-lid', Path().M(.06, .32).L(.94, .32).L(.94, .47).L(.06, .47).Z(), None, ar, coll,
         layer=on(box, .5, .46) - .03, puff=.35, flat=.02, mat=toy(f'gift-{v}-l', b, image=L.image(f'gift-{v}-ld')))
    ball(f'gift-{v}-knot', (.5, -.09, -.315), (.06, .05, .05), rm, coll)


def sprites():
    out = [sprite(SCENE, 'BALLOON', f'balloon-{v}', 1.3, lambda c, v=v: balloon(v, c), variant=v) for v in BALLOON]
    out += [sprite(SCENE, 'FLAG', f'flag-{v}', 1.1, lambda c, v=v: flag(v, c), anchor=(.5, .05), px=256, variant=v)
            for v in FLAG]
    out += [sprite(SCENE, 'GIFT', f'gift-{v}', 1.05, lambda c, v=v: gift(v, c), anchor=(.5, 1), variant=v, ground=True)
            for v in GIFT]
    return out
