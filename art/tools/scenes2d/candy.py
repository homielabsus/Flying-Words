"""Candy Land: cane, gumdrops, lollipops, wrapped sweets, donut, cupcake, ice cream,
candy cloud (CANE, GUMDROP, LOLLI, WRAPPED, DONUT, CUPCAKE, ICECREAM, CLOUD)."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eyes, face_decal, blobs, tube, curve, part, sprite, on, mix
from scenes2d.space import torus
from scenes2d import common

SCENE = 'candy'


def poly(pts):
    p = Path()
    p.subs.append(list(pts))
    return p


def stripes(P, ar, cols, w, slope=1.0):
    """Diagonal stripes over the whole box, colours in turn."""
    k = 0
    x, end = min(0, -ar * slope) - w, max(1, 1 - ar * slope) + w
    while x < end:
        P.fill(poly([(x, 0), (x + w, 0), (x + w + ar * slope, ar), (x + ar * slope, ar)]), cols[k % len(cols)])
        x += w
        k += 1


def cane(coll):
    ar = 2.1
    P = Paint(512, ar, bg='#ffffff')
    stripes(P, ar, ['#ffffff', '#ff3b5c', '#ffffff', '#ff9aa8'], .07, slope=-.8)
    pts = [(.26, 1.99)] + curve((.26, .52), (.26, .1), (.8, .1), (.8, .52), n=40) + [(.8, .66)]
    inflate('cane', tube(pts, .22), toy('cane-m', '#ffffff', rough=.25, coat=.7, image=P.image('cane-d')), ar, puff=.5,
            coll=coll)


GUM = {'red': ('#ff9aa8', '#ff3b5c', '#a3123b'), 'green': ('#b6f0a0', '#3fbf4a', '#1f7a2a'),
       'purple': ('#e2c8ff', '#9b5cff', '#5b21b6'), 'orange': ('#ffd0a0', '#ff8a1a', '#a84a00')}


def gum(v, coll):
    ar = .85
    a, b, e = GUM[v]
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.42, .3, .26, .16), a, soft=.14)
    P.fill(Path().ellipse(.5, .74, .46, .1), e, .5, soft=.08)
    for i in range(46):  # sugar
        x, y = .14 + (i * .618) % 1 * .72, .2 + (i * .382 + i * i * .0137) % 1 * .58
        P.fill(Path().ellipse(x, y, .012, .012), '#ffffff', .8)
    part(f'gum-{v}', Path().M(.08, .74).C(.06, .06, .94, .06, .92, .74).Q(.5, .8, .08, .74).Z(), None, ar, coll, puff=.65,
         mat=toy(f'gum-{v}-m', b, rough=.6, coat=.1, image=P.image(f'gum-{v}-d')))


LOLLI = {'pink': ['#ff5fa2', '#ffffff'], 'rainbow': ['#ff4d6d', '#ffd23f', '#4cd964', '#3cb4ff', '#b45cff'],
         'mint': ['#3fd1a8', '#ffffff']}


def lolli(v, coll):
    cols = LOLLI[v]
    n = len(cols) * (3 if len(cols) == 2 else 1)
    P = Paint(1024, 1, bg=cols[-1])
    for i in range(n):  # swirled bands
        a0 = i / n * 2 * math.pi
        a1 = a0 + 2 * math.pi / n
        out, back = [], []
        for k in range(61):
            r = .5 * k / 60
            tw = r * 9
            out.append((.5 + r * math.cos(a0 + tw), .5 + r * math.sin(a0 + tw)))
            back.append((.5 + r * math.cos(a1 + tw), .5 + r * math.sin(a1 + tw)))
        P.fill(poly(out + back[::-1]), cols[i % len(cols)])
    P.fill(Path().ellipse(.36, .3, .16, .1, -.6), '#ffffff', .35, soft=.08)
    part(f'lolli-{v}', Path().ellipse(.5, .5, .46, .46), None, 1, coll, puff=.4,
         mat=toy(f'lolli-{v}-m', cols[0], rough=.2, coat=.8, image=P.image(f'lolli-{v}-d')))


WRAP = {'pink': ('#ffc2e2', '#ff4fa3', '#a3125f'), 'blue': ('#bfe6ff', '#2b9bff', '#13508a'),
        'yellow': ('#fff3a0', '#ffc21a', '#a87a00')}


def wrap(v, coll):
    ar = .5
    a, b, e = WRAP[v]
    W = Paint(512, ar, bg=a)
    for x in (.08, .14, .2, .8, .86, .92):
        W.stroke(Path().M(.5 + (x - .5) * .45, .25).L(x, .1 if x < .5 else .1), .006, b, .5, closed=False)
    for d in (-1, 1):
        part(f'wrap-{v}-end{d}', Path().M(.5 + d * .16, .2).L(.5 + d * .46, .06).Q(.5 + d * .4, .25, .5 + d * .46, .44)
             .L(.5 + d * .16, .3).Z(), None, ar, coll, layer=.03, puff=.3,
             mat=toy(f'wrap-{v}-e', a, rough=.3, coat=.6, image=W.image(f'wrap-{v}-ed')))
    P = Paint(512, ar, bg=b)
    stripes(P, ar, [b, b, '#ffffff'], .05)
    P.fill(Path().ellipse(.44, .19, .12, .05), '#ffffff', .4, soft=.06)
    part(f'wrap-{v}', Path().ellipse(.5, .25, .22, .16), None, ar, coll, puff=.65,
         mat=toy(f'wrap-{v}-m', b, rough=.25, coat=.7, image=P.image(f'wrap-{v}-d')))


def donut(coll):
    dough = toy('dough', '#e3a35a', rough=.5)
    torus('donut', .275, .165, (.5, 0, -.5), math.pi / 2, 0, dough, coll).scale[2] = .55
    icing = toy('icing', '#ff8cc6', rough=.3, coat=.6)
    ice = torus('donut-icing', .272, .135, (.5, -.035, -.49), math.pi / 2, 0, icing, coll)
    ice.scale[2] = .55
    cols = ['#ffffff', '#ffd23f', '#3cb4ff', '#4cd964', '#b45cff', '#ff4d6d']
    for i in range(26):
        t = i * 2.39996
        dr = ((i * .618) % 1 - .5) * .17
        rho = .272 + dr
        depth = -.035 - .55 * math.sqrt(max(.135 ** 2 - dr * dr, 0)) + .004
        x, z = .5 + rho * math.cos(t), -.49 + rho * math.sin(t)
        rad = (.028, .012, .012) if i % 2 else (.012, .012, .028)
        ball(f'sprinkle{i}', (x, depth, z), rad, toy(f'spr{i % 6}', cols[i % 6], rough=.3), coll, seg=16)


def cupcake(coll):
    ar = 1.15
    C = Paint(512, ar, bg='#7cc8ff')
    for k in range(9):
        x = .16 + k * .085
        C.stroke(Path().M(x, .62).L(.26 + (x - .16) * .71, 1.1), .025, '#bfe6ff', .9, closed=False)
    C.fill(Path().ellipse(.5, 1.08, .3, .06), '#5aa8ec', .7, soft=.05)
    face_decal(C, .5, .86, .045, ink='#13385f')
    case = part('cupcake-case', Path().M(.16, .62).L(.84, .62).L(.74, 1.1).L(.26, 1.1).Z(), None, ar, coll, layer=.02, puff=.4,
                mat=toy('case-m', '#7cc8ff', rough=.45, image=C.image('case-d')))
    eyes(case, .5, .83, .045, coll, r=.034)
    puffs = [(.2, .56, .12), (.35, .54, .14), (.5, .54, .14), (.65, .54, .14), (.8, .56, .12),
             (.33, .41, .12), (.5, .39, .14), (.67, .41, .12), (.5, .27, .1)]
    F = Paint(1024, ar, bg='#ff9ac8')
    F.fill(Path().ellipse(.42, .32, .26, .14), '#fff0f8', soft=.14)
    for y, w in ((.49, .36), (.35, .22)):
        F.stroke(Path().M(.5 - w, y).Q(.5, y + .06, .5 + w, y), .014, '#ff6fae', .6, closed=False)
    cols = ['#ffd23f', '#3cb4ff', '#4cd964', '#b45cff', '#ffffff']
    for i in range(30):
        x, y = .16 + (i * .618) % 1 * .68, .22 + (i * .382 + i * i * .011) % 1 * .4
        F.fill(Path().ellipse(x, y, .02, .007, (i % 5) * .7), cols[i % 5])
    part('cupcake', blobs(puffs, .5, .46), None, ar, coll, puff=.6, mat=toy('frost-m', '#ff9ac8', rough=.4, image=F.image('frost-d')))
    inflate('cupcake-stem', tube(curve((.5, .12), (.52, .06), (.58, .03)), .015), toy('stem', '#3a8a2a'), ar, layer=-.05,
            puff=.2, coll=coll)
    ball('cupcake-cherry', (.5, -.12, -.16), .08, toy('cherry', '#ff2e4d', rough=.2, coat=.8), coll)


def scoop(y):
    p = Path().M(.84, y + .2)
    p.C(.9, y - .1, .1, y - .1, .16, y + .2)
    for k in range(5):  # a scalloped, dripping bottom edge
        x0 = .16 + k * .136
        p.Q(x0 + .068, y + (.34 if k % 2 else .28), x0 + .136, y + .2)
    return p.Z()


def icecream(coll):
    ar = 1.7
    W = Paint(512, ar, bg='#f0b468')
    for k in range(-8, 12):
        W.stroke(Path().M(k * .1, .8).L(k * .1 + .9, 1.7), .012, '#d48a3a', .9, closed=False)
        W.stroke(Path().M(k * .1, .8).L(k * .1 - .9, 1.7), .012, '#d48a3a', .9, closed=False)
    W.fill(Path().ellipse(.4, 1.0, .08, .14), '#ffd08a', .6, soft=.08)
    part('icecream-cone', poly([(.22, .82), (.78, .82), (.5, 1.66)]), None, ar, coll, layer=.05, puff=.35,
         mat=toy('cone-m', '#f0b468', rough=.55, image=W.image('cone-d')))
    for i, (y, a, b) in enumerate([(.62, '#ffe0ee', '#ff8cc0'), (.36, '#e2fff2', '#6fe0b0')]):
        P = Paint(512, ar, bg=b)
        P.fill(Path().ellipse(.4, y + .02, .22, .1), a, soft=.12)
        if i == 0:
            face_decal(P, .5, y + .14, .05)
        body = part(f'icecream-{i}', scoop(y), None, ar, coll, layer=.025 - i * .025, puff=.6,
                    mat=toy(f'scoop-{i}', b, rough=.5, image=P.image(f'scoop-{i}-d')))
        if i == 0:
            eyes(body, .5, y + .11, .05, coll, r=.036)
    ball('icecream-cherry', (.5, -.12, -.2), .075, toy('cherry', '#ff2e4d', rough=.2, coat=.8), coll)
    inflate('icecream-stem', tube(curve((.5, .15), (.53, .08), (.6, .05)), .015), toy('stem', '#3a8a2a'), ar, layer=-.05,
            puff=.2, coll=coll)


def sprites():
    out = [sprite(SCENE, 'CANE', 'cane', 2.1, cane, anchor=(.26, .98), ground=True)]
    out += [sprite(SCENE, 'GUMDROP', f'gum-{v}', .85, lambda c, v=v: gum(v, c), anchor=(.5, .95), variant=v) for v in GUM]
    out += [sprite(SCENE, 'LOLLI', f'lolli-{v}', 1, lambda c, v=v: lolli(v, c), variant=v) for v in LOLLI]
    out += [sprite(SCENE, 'WRAPPED', f'wrap-{v}', .5, lambda c, v=v: wrap(v, c), variant=v) for v in WRAP]
    out += [sprite(SCENE, 'DONUT', 'donut', 1, donut),
            sprite(SCENE, 'CUPCAKE', 'cupcake', 1.15, cupcake),
            sprite(SCENE, 'ICECREAM', 'icecream', 1.7, icecream),
            sprite(SCENE, 'CLOUD', 'cloud-candy', .62, lambda c: common.cloud('candy', c), variant='candy')]
    return out
