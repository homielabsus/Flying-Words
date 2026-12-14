"""Garden: daisy, tulips, sunflower, cosmos, forget-me-nots, leaf, petal, bee (+ wing),
butterfly wings (+ body). Layouts follow index.html (DAISY, TULIP, SUNFLOWER, COSMOS,
FORGETMENOT, LEAF, PETAL, BEE, BEE_WING, WING, BFLY_BODY)."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eyes, face_decal, tube, curve, part, sprite, on, mix

SCENE = 'garden'


def poly(pts):
    p = Path()
    p.subs.append(list(pts))
    return p


def petal_pts(cx, cy, a, r0, r1, w, n=40, tip=1.0):
    """A petal from radius r0 to r1 along angle a: round (tip 1) or pointed (tip < 1)."""
    ca, sa = math.cos(a), math.sin(a)
    side = [(r0 + (r1 - r0) * i / n, w * math.sin(math.pi * (i / n) ** tip) ** .7) for i in range(n + 1)]
    pts = [(x, -y) for x, y in side] + [(x, y) for x, y in reversed(side)]
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def daisy(coll):
    for ring, (col, ln, layer, off) in enumerate([('#efe8fb', .23, .04, math.pi / 13), ('#ffffff', .25, .02, 0)]):
        mat = toy(f'daisy-p{ring}', col, rough=.45)
        for k in range(13):
            a = off + k / 13 * 2 * math.pi
            inflate(f'daisy-p{ring}-{k}', poly(petal_pts(.5, .5, a, .1, .1 + ln + .07, .07)), mat, 1, layer=layer,
                    puff=.3, coll=coll)
    P = Paint(512, 1, bg='#ffc21a')
    P.fill(Path().ellipse(.45, .44, .1, .09), '#ffe680', soft=.06)
    P.fill(Path().ellipse(.55, .6, .12, .07), '#f59f0b', .8, soft=.06)
    part('daisy-centre', Path().ellipse(.5, .5, .16, .16), None, 1, coll, puff=.55,
         mat=toy('daisy-c', '#ffc21a', image=P.image('daisy-c-d')))


TULIP = {'red': ('#ff9aa8', '#ff4d6d', '#c9184a', '#a3123b'), 'pink': ('#ffd1e8', '#ff8cc6', '#e0479e', '#b8357f'),
         'yellow': ('#fff3a8', '#ffd23f', '#f59e0b', '#c77b06'), 'purple': ('#e9d0ff', '#b97cff', '#7c3aed', '#5b21b6')}


def tulip(v, coll):
    ar = 1.05
    a, b, c, e = TULIP[v]
    part(f'tulip-{v}-back', Path().M(.32, .55).C(.3, .3, .42, .14, .5, .06).C(.58, .14, .7, .3, .68, .55).Z(), c, ar, coll,
         layer=.04, puff=.35)
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.5, .2, .4, .16), a, soft=.12)
    P.fill(Path().ellipse(.5, .95, .3, .14), c, .9, soft=.12)
    cup = (Path().M(.18, .2).C(.14, .55, .2, .95, .5, .97).C(.8, .95, .86, .55, .82, .2).C(.74, .3, .66, .36, .6, .44)
           .L(.5, .3).L(.4, .44).C(.34, .36, .26, .3, .18, .2))
    body = part(f'tulip-{v}', cup, None, ar, coll, puff=.6, mat=toy(f'tulip-{v}-m', b, image=P.image(f'tulip-{v}-d')))
    F = Paint(512, ar, bg=b)
    F.fill(Path().ellipse(.5, .42, .08, .14), a, .9, soft=.08)
    part(f'tulip-{v}-front', Path().M(.5, .97).C(.36, .8, .36, .5, .5, .3).C(.64, .5, .64, .8, .5, .97).Z(), None, ar, coll,
         layer=on(body, .5, .65) - .015, puff=.3, mat=toy(f'tulip-{v}-f', b, image=F.image(f'tulip-{v}-fd')))


def sunflower(coll):
    for ring, (col, tipc, layer, off, r1) in enumerate([('#f59e0b', '#ffc21a', .04, math.pi / 16, .42),
                                                         ('#ffc21a', '#ffe680', .02, 0, .39)]):
        P = Paint(512, 1, bg=col)
        P.fill(Path().ellipse(.5, .5, .5, .5), tipc)
        P.fill(Path().ellipse(.5, .5, .3, .3), col, soft=.1)
        mat = toy(f'sun-p{ring}', col, rough=.45, image=P.image(f'sun-p{ring}-d'))
        for k in range(16):
            a = off + k / 16 * 2 * math.pi
            inflate(f'sunflower-p{ring}-{k}', poly(petal_pts(.5, .5, a, .12, r1, .07, tip=.75)), mat, 1, layer=layer,
                    puff=.3, coll=coll)
    P = Paint(1024, 1, bg='#6b3a1e')
    for i in range(140):  # seeds in a sunflower spiral
        r = .19 * math.sqrt(i / 140)
        t = i * 2.39996
        P.fill(Path().ellipse(.5 + r * math.cos(t), .5 + r * math.sin(t), .009, .009), '#4a2511', .8)
    P.fill(Path().ellipse(.45, .42, .1, .07), '#a0522d', .6, soft=.08)
    face_decal(P, .5, .5, .062, ink='#2a1206', cheek='#ff7a5a')
    body = part('sunflower-centre', Path().ellipse(.5, .5, .2, .2), None, 1, coll, puff=.45,
                mat=toy('sunflower-c', '#6b3a1e', rough=.5, image=P.image('sunflower-c-d')))
    eyes(body, .5, .47, .062, coll, r=.045)


COSMOS = {'pink': ('#e0479e', '#ffc2e2', '#c2377f'), 'coral': ('#ff6b4a', '#ffd0bf', '#d9462a'),
          'lilac': ('#9b5de5', '#e7d4ff', '#7a40c9')}


def cosmos(v, coll):
    inner, outer, e = COSMOS[v]
    P = Paint(1024, 1, bg=outer)
    for k in range(6, 0, -1):  # a smooth fade from the centre out
        r = .46 * k / 6
        P.fill(Path().ellipse(.5, .5, r, r), mix(inner, outer, (k / 6) ** 1.2), soft=.06)
    mat = toy(f'cosmos-{v}-m', inner, rough=.45, image=P.image(f'cosmos-{v}-d'))
    for k in range(6):
        a = k / 6 * 2 * math.pi - math.pi / 2
        pts = []
        for i in range(41):
            t = i / 40
            hw = .2 * (t ** .6) * (1 - .15 * t) if t < .9 else .2 * .9 ** .6 * .87 * (1 - (t - .9) / .1 * .25)
            pts.append((.04 + .41 * t, hw))
        end = [(.45 - .015, .13), (.45, .07), (.45 - .035, 0), (.45, -.07), (.45 - .015, -.13)]  # notched end
        outline = [(x, -y) for x, y in pts] + end[::-1][1:-1] + [(x, y) for x, y in reversed(pts)]
        ca, sa = math.cos(a), math.sin(a)
        inflate(f'cosmos-{v}-p{k}', poly([(.5 + x * ca - y * sa, .5 + x * sa + y * ca) for x, y in outline]), mat, 1,
                layer=.02 + .004 * k, puff=.28, coll=coll)
    C = Paint(256, 1, bg='#ffc21a')
    C.fill(Path().ellipse(.47, .47, .06, .05), '#ffe680', soft=.04)
    part(f'cosmos-{v}-centre', Path().ellipse(.5, .5, .1, .1), None, 1, coll, layer=-.01, puff=.6,
         mat=toy('cosmos-c', '#ffc21a', image=C.image('cosmos-c-d')))


FMN = {'blue': ('#9ecbff', '#4a8dff'), 'white': ('#ffffff', '#e2dcf5'), 'pink': ('#ffd1ea', '#ff8cc6')}


def fmn(v, coll):
    a, b = FMN[v]
    P = Paint(256, 1, bg=b)
    P.fill(Path().ellipse(.5, .5, .32, .32), a, soft=.1)
    mat = toy(f'fmn-{v}-m', b, rough=.45, image=P.image(f'fmn-{v}-d'))
    for k in range(5):
        t = k / 5 * 2 * math.pi - math.pi / 2
        inflate(f'fmn-{v}-p{k}', Path().ellipse(.5 + .22 * math.cos(t), .5 + .22 * math.sin(t), .2, .2), mat, 1,
                puff=.4, coll=coll)
    part(f'fmn-{v}-c', Path().ellipse(.5, .5, .1, .1), '#ffd23f', 1, coll, layer=-.02, puff=.5)


def leaf(coll):
    ar = .42
    P = Paint(1024, ar, bg='#4cc75a')
    P.fill(Path().ellipse(.45, .12, .45, .1), '#7ee081', soft=.1)
    P.fill(Path().ellipse(.55, .34, .45, .08), '#2e9e4f', soft=.1)
    P.stroke(Path().M(.04, .21).Q(.5, .19, .96, .21), .012, '#2a8a44', .8, closed=False)
    for x in (.2, .35, .5, .65, .8):
        for d in (-1, 1):
            P.stroke(Path().M(x, .21).Q(x + .06, .21 + d * .06, x + .12, .21 + d * .11 * (1 - x * .6)), .007, '#2a8a44', .6,
                     closed=False)
    part('leaf', Path().M(.02, .21).C(.25, -.04, .7, -.02, .98, .21).C(.7, .44, .25, .46, .02, .21).Z(), None, ar, coll,
         puff=.35, mat=toy('leaf-m', '#4cc75a', image=P.image('leaf-d')))


def petal(coll):
    ar = .6
    P = Paint(256, ar, bg='#ff8cc6')
    P.fill(Path().ellipse(.3, .25, .3, .18), '#ffe3f1', soft=.18)
    part('petal', Path().M(.05, .3).C(.3, -.05, .85, 0, .95, .3).C(.85, .6, .3, .65, .05, .3).Z(), None, ar, coll, puff=.3,
         mat=toy('petal-m', '#ff8cc6', rough=.45, image=P.image('petal-d')))


def bee(coll):
    ar = .8
    ink = toy('bee-ink', '#3b2a1a', rough=.4)
    part('bee-stinger', Path().M(.8, .45).L(.95, .5).L(.8, .55).Z(), '#3b2a1a', ar, coll, layer=.03, puff=.3)
    P = Paint(1024, ar, bg='#ffc21a')
    P.fill(Path().ellipse(.45, .34, .25, .1), '#ffe680', soft=.1)
    for x in (.42, .58, .74):
        w = .07 * (1 - (x - .5) ** 2 * 2)
        P.fill(Path().ellipse(x, .48, w / 2 + .005, .3), '#3b2a1a')
    P.fill(Path().ellipse(.16, .44, .14, .2), '#ffc21a')  # the face stays clear of stripes
    face_decal(P, .27, .47, .045, ink='#2a1a0a')
    body = part('bee', Path().ellipse(.5, .48, .34, .26), None, ar, coll, puff=.8,
                mat=toy('bee-m', '#ffc21a', image=P.image('bee-d')))
    for d in (-1, 1):
        inflate(f'bee-ant{d}', tube(curve((.24 + d * .03, .27), (.22 + d * .04, .17), (.17 + d * .07, .1)), .018), ink, ar,
                layer=.02, puff=.25, coll=coll)
        ball(f'bee-ant-tip{d}', (.17 + d * .07, 0, -.1), .025, ink, coll)
    eyes(body, .27, .43, .045, coll, r=.036, look=(-.2, 0))


def bee_wing(coll):
    P = Paint(256, 1, bg='#dff3ff')
    P.fill(Path().ellipse(.5, .5, .4, .24, -.5), '#ffffff', .8, soft=.12)
    P.stroke(Path().M(.2, .75).Q(.5, .5, .85, .3), .012, '#9fc9e8', .7, closed=False)
    part('bee-wing', Path().ellipse(.5, .5, .46, .3, -.5), None, 1, coll, puff=.25,
         mat=toy('bee-wing-m', '#dff3ff', rough=.2, coat=.8, image=P.image('bee-wing-d')))


def bee_parts():
    base = dict(model='BEE_WING', file='2d/garden/bee-wing.webp', ar=1, anchor=[.1, .9], size=.55, fit=False,
                moves='flaps by sy', build=bee_wing, outline='#5a7ea0')
    return [dict(base, name='bee-wing', at=[.02, -.12], behind=True, rot=.2),
            dict(base, name='bee-wing', at=[.1, -.12], behind=False)]


WING = {'pink': ('#ff3d9a', '#ffe0f0', '#e0428f', '#a3195f'), 'blue': ('#1f6bff', '#c8f8ff', '#3b78e8', '#173f9e'),
        'orange': ('#ff6a00', '#ffe27a', '#e9731b', '#8a3b00')}


def wing(v, coll):
    ar = 1.05
    root, tip, band, e = WING[v]
    P = Paint(1024, ar, bg=tip)
    for k in range(10, 0, -1):
        r = .95 * k / 10
        P.fill(Path().ellipse(0, .52, r, r * 1.05), mix(root, tip, (k / 10) ** 1.3))
    P.stroke(Path().M(.03, .5).C(.06, .14, .48, -.02, .84, .06).C(1.02, .12, .98, .38, .82, .46), .05, band, .9, closed=False)
    P.stroke(Path().M(.72, .76).C(.8, .92, .62, 1.03, .45, .97).C(.24, .9, .08, .74, .03, .53), .045, band, .9, closed=False)
    for x, y, r in ((.78, .14, .03), (.9, .26, .025), (.84, .38, .022), (.6, .9, .028), (.42, .92, .022), (.68, .8, .02)):
        P.fill(Path().ellipse(x, y, r, r), '#ffffff', .95)
    hx, hy, hr = .52, .3, .085  # a heart
    h = Path()
    h.subs.append([(hx + hr * 16 * math.sin(t) ** 3 / 16,
                    hy - hr * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
                   for t in [i / 60 * 2 * math.pi for i in range(60)]])
    P.fill(h, '#ffffff', .9)
    mat = toy(f'wing-{v}-m', root, rough=.35, image=P.image(f'wing-{v}-d'))
    part(f'wing-{v}-upper', Path().M(.03, .5).C(.06, .14, .48, -.02, .84, .06).C(1.02, .12, .98, .38, .82, .46)
         .C(.58, .55, .3, .54, .03, .52).Z(), None, ar, coll, puff=.3, mat=mat)
    part(f'wing-{v}-lower', Path().M(.03, .53).C(.3, .53, .62, .6, .72, .76).C(.8, .92, .62, 1.03, .45, .97)
         .C(.24, .9, .08, .74, .03, .53).Z(), None, ar, coll, layer=.02, puff=.3, mat=mat)


def bfly_body(coll):
    ar = 1.9
    purple = '#7d5a96'
    ink = toy('bfly-ink', '#4a2d5c', rough=.4)
    for d in (-1, 1):
        inflate(f'bfly-ant{d}', tube(curve((.5 + d * .06, .34), (.5 + d * .2, .1), (.5 + d * .38, .08)), .03), ink, ar,
                layer=.02, puff=.25, coll=coll)
        ball(f'bfly-tip{d}', (.5 + d * .38, 0, -.08), .05, toy('bfly-tip', '#ff5fa2', rough=.3), coll)
    A = Paint(512, ar, bg=purple)
    for y in (.85, 1.05, 1.25, 1.45):
        A.fill(Path().ellipse(.5, y, .2, .035), '#5e3f78', .8, soft=.02)
    part('bfly-abdomen', Path().ellipse(.5, 1.18, .14, .6), None, ar, coll, layer=.02, puff=.6,
         mat=toy('bfly-ab', purple, image=A.image('bfly-ab-d')))
    P = Paint(512, ar, bg='#9c7ab6')
    P.fill(Path().ellipse(.44, .42, .12, .1), '#c4a6db', soft=.08)
    face_decal(P, .5, .52, .085, ink='#2a1238')
    head = part('bfly-head', Path().ellipse(.5, .5, .24, .24), None, ar, coll, puff=.8,
                mat=toy('bfly-head-m', '#9c7ab6', image=P.image('bfly-head-d')))
    eyes(head, .5, .48, .085, coll, r=.06)


def wing_parts(v):
    return [dict(name=f'wing-{v}', model='WING', file=f'2d/garden/wing-{v}.webp', ar=1.05, anchor=[0, .5], size=1,
                 at=[0, 0], behind=False, sx=-1, moves='flaps by sx with the other wing'),
            dict(name='bfly-body', model='BFLY_BODY', file='2d/garden/bfly-body.webp', ar=1.9, anchor=[.5, .5], size=.4,
                 at=[0, .12], behind=False, build=bfly_body)]


def sprites():
    out = [sprite(SCENE, 'DAISY', 'daisy', 1, daisy, px=1024),
           sprite(SCENE, 'SUNFLOWER', 'sunflower', 1, sunflower, px=1024)]
    out += [sprite(SCENE, 'TULIP', f'tulip-{v}', 1.05, lambda c, v=v: tulip(v, c), anchor=(.5, 1), px=1024, variant=v,
                   ground=True) for v in TULIP]
    out += [sprite(SCENE, 'COSMOS', f'cosmos-{v}', 1, lambda c, v=v: cosmos(v, c), px=1024, variant=v) for v in COSMOS]
    out += [sprite(SCENE, 'FORGETMENOT', f'fmn-{v}', 1, lambda c, v=v: fmn(v, c), px=256, variant=v) for v in FMN]
    out += [sprite(SCENE, 'LEAF', 'leaf', .42, leaf, anchor=(0, .5), px=1024),
            sprite(SCENE, 'PETAL', 'petal', .6, petal, px=256, lines=False),
            sprite(SCENE, 'BEE', 'bee', .8, bee, faces='left', parts=bee_parts())]
    out += [sprite(SCENE, 'WING', f'wing-{v}', 1.05, lambda c, v=v: wing(v, c), anchor=(0, .5), variant=v,
                   parts=wing_parts(v)) for v in WING]
    return out
