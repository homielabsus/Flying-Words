"""Dino Land: volcano, brontosaurus, pterosaur (+ wing), triceratops, eggs, palm, fern
(VOLCANO, BRONTO, PTERO, PTERO_WING, TRICERA, EGG, PALM, FERN). The volcano's smoke
stays in code."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, tube, curve, part, sprite, on, mix
from scenes2d import common

SCENE = 'dino'


def poly(pts):
    p = Path()
    p.subs.append(list(pts))
    return p


def leg(name, x, y0, y1, w, color, ar, coll, layer):
    return part(name, Path().M(x - w / 2, y0).L(x + w / 2, y0).L(x + w / 2, y1 - w / 2).Q(x + w / 2, y1, x, y1)
                .Q(x - w / 2, y1, x - w / 2, y1 - w / 2).Z(), color, ar, coll, layer=layer, puff=.35)


def volcano(coll):
    ar = .62
    P = Paint(1024, ar, bg='#9a5e36')
    P.fill(Path().ellipse(.32, .3, .3, .3), '#c48a5a', soft=.2)
    P.fill(Path().ellipse(.72, .6, .34, .14), '#6e3e22', .9, soft=.14)
    for x, ln, w in ((.44, .2, .03), (.52, .28, .036), (.57, .16, .028)):  # lava runs from the rim
        s = Path().M(x - w, .12)
        s.Q(x - w * 1.2 - (x - .5) * .3, .12 + ln * .5, x - (x - .5) * .5 - w * .4, .12 + ln)
        s.Q(x - (x - .5) * .5, .14 + ln + .02, x - (x - .5) * .5 + w * .4, .12 + ln)
        s.Q(x + w * 1.2 - (x - .5) * .3, .12 + ln * .5, x + w, .12)
        s.Z()
        P.fill(s, '#ff7a1a')
        P.fill(Path().ellipse(x - (x - .5) * .2, .17 + ln * .3, w * .4, ln * .3), '#ffd23f', .8, soft=.02)
    cone = Path().M(0, .62).C(.2, .5, .32, .2, .4, .12).L(.6, .12).C(.68, .2, .8, .5, 1, .62).Z()
    body = part('volcano', cone, None, ar, coll, puff=.45, mat=toy('volcano-m', '#9a5e36', rough=.55, image=P.image('volcano-d')))
    part('volcano-crater', Path().ellipse(.5, .125, .1, .028), None, ar, coll, layer=on(body, .5, .14) - .01, puff=.2,
         mat=toy('crater', '#ff9a2a', rough=.3, emit='#ff7a1a', emit_strength=1.5))


def bronto(coll):
    ar = .72
    g, d, e = '#4fbf45', '#3a9a36', '#26702a'
    for x in (.27, .5):
        leg(f'bronto-far{x}', x, .52, .665, .09, d, ar, coll, .05)
    P = Paint(1024, ar, bg=g)
    P.fill(Path().ellipse(.4, .4, .2, .06), '#a6ec7a', soft=.1)
    P.fill(Path().ellipse(.46, .63, .18, .05), '#c9f29a', .9, soft=.06)
    for x, y, r in ((.36, .45, .03), (.46, .42, .025), (.54, .47, .02), (.3, .5, .02), (.7, .3, .015)):
        P.fill(Path().ellipse(x, y, r * 1.3, r), '#3a9a36', .7)
    P.fill(Path().ellipse(.9, .145, .02, .012), '#ff7aa0', .6)
    P.stroke(Path().M(.88, .155).Q(.9, .17, .92, .15), .006, fw.INK, closed=False)
    outline = (Path().M(.03, .36).Q(.14, .44, .26, .4).C(.36, .33, .5, .33, .56, .38).C(.66, .33, .7, .16, .77, .08)
               .C(.82, .03, .93, .06, .935, .12).C(.935, .17, .88, .19, .84, .18).C(.8, .26, .78, .42, .66, .56)
               .C(.62, .66, .5, .67, .4, .66).C(.3, .65, .24, .6, .22, .55).Q(.12, .5, .03, .36))
    body = part('bronto', outline, None, ar, coll, puff=.6, mat=toy('bronto-m', g, image=P.image('bronto-d')))
    for x in (.33, .56):
        leg(f'bronto-near{x}', x, .56, .675, .095, g, ar, coll, on(body, x, .6) - .02)
    eye('bronto-eye', body, .86, .1, .028, coll)


def ptero(coll):
    ar = .62
    pur, lt = '#8b5cf6', '#d8bfff'
    org = toy('ptero-org', '#ff9a2a', rough=.4)
    for x in (.38, .44):
        inflate(f'ptero-leg{x}', tube([(x, .45), (x + .01, .56)], .022), org, ar, layer=.04, puff=.25, coll=coll)
        part(f'ptero-foot{x}', Path().ellipse(x + .02, .57, .03, .013), None, ar, coll, layer=.035, puff=.25, mat=org)
    part('ptero-tail', poly([(.22, .38), (.04, .44), (.22, .45)]), pur, ar, coll, layer=.03, puff=.25)
    part('ptero-crest', Path().M(.66, .28).Q(.56, .1, .44, .12).Q(.56, .2, .62, .32).Z(), '#ff7ad9', ar, coll, layer=.025,
         puff=.3)
    P = Paint(512, ar, bg=pur)
    P.fill(Path().ellipse(.4, .37, .18, .04), lt, soft=.06)
    P.fill(Path().ellipse(.42, .46, .14, .03), '#efe2ff', .9, soft=.03)
    body = part('ptero', Path().ellipse(.4, .41, .2, .09), None, ar, coll, puff=.6, mat=toy('ptero-m', pur, image=P.image('ptero-d')))
    part('ptero-beak', Path().M(.74, .3).Q(.88, .32, .99, .37).Q(.88, .39, .74, .4).Z(), None, ar, coll, layer=.005,
         puff=.35, mat=org)
    H = Paint(256, ar, bg=pur)
    H.fill(Path().ellipse(.68, .31, .06, .04), lt, soft=.04)
    H.fill(Path().ellipse(.7, .385, .025, .014), '#ff7aa8', .7)
    head = part('ptero-head', Path().ellipse(.7, .34, .085, .085), None, ar, coll, layer=on(body, .6, .4) - .02, puff=.7,
                mat=toy('ptero-h', pur, image=H.image('ptero-hd')))
    eye('ptero-eye', head, .72, .32, .03, coll)


def ptero_wing(coll):
    ar = .9
    P = Paint(512, ar, bg='#9468f7')
    P.fill(Path().ellipse(.92, .08, .3, .16), '#e2d2ff', soft=.14)
    P.fill(Path().ellipse(.1, .86, .3, .3), '#8b5cf6', soft=.15)
    P.stroke(Path().M(.12, .84).L(.36, .36).L(.9, .08), .02, '#6a3fd0', .8, closed=False)  # the finger bone
    part('ptero-wing', Path().M(.1, .86).L(.36, .34).L(.94, .06).Q(.82, .26, .76, .3).Q(.66, .38, .6, .44)
         .Q(.5, .56, .44, .6).Q(.32, .76, .22, .86).Z(), None, ar, coll, puff=.25,
         mat=toy('ptero-wing-m', '#9468f7', rough=.4, image=P.image('ptero-wing-d')))


def ptero_parts():
    base = dict(name='ptero-wing', model='PTERO_WING', file='2d/dino/ptero-wing.webp', ar=.9, anchor=[.1, .86], fit=False,
                build=ptero_wing, sx=-1, moves='flaps by rot (-.7 + .7 sin)')
    return [dict(base, size=.8, at=[.1, -.06], behind=True, alpha=.75, rot=-.75),
            dict(base, size=.95, at=[-.025, -.02], behind=False, rot=-.7)]


def tricera(coll):
    ar = .66
    o, lt, e = '#ff7a1a', '#ffc07a', '#9a3f00'
    for x in (.24, .48):
        leg(f'tricera-far{x}', x, .48, .6, .085, '#e0650e', ar, coll, .05)
    P = Paint(1024, ar, bg=o)
    P.fill(Path().ellipse(.4, .34, .2, .06), lt, soft=.1)
    P.fill(Path().ellipse(.44, .55, .16, .04), '#ffd9a8', .9, soft=.05)
    for x, y, r in ((.34, .4, .025), (.44, .37, .02), (.28, .45, .018)):
        P.fill(Path().ellipse(x, y, r * 1.3, r), '#e0650e', .8)
    outline = (Path().M(.03, .34).Q(.1, .4, .22, .36).C(.3, .28, .52, .28, .6, .34).C(.66, .4, .66, .52, .6, .56)
               .C(.5, .6, .34, .6, .24, .54).Q(.1, .48, .03, .34))
    body = part('tricera', outline, None, ar, coll, puff=.6, mat=toy('tricera-m', o, image=P.image('tricera-d')))
    F = Paint(512, ar, bg='#ffc93c')
    F.fill(Path().ellipse(.66, .34, .16, .16), '#ff9a3c', soft=.1)
    F.fill(Path().ellipse(.66, .34, .1, .1), '#ffe066', soft=.06)
    for k in range(7):
        a = -math.pi * .95 + k / 6 * math.pi * .9
        F.fill(Path().ellipse(.66 + .125 * math.cos(a), .34 + .125 * math.sin(a), .016, .016), '#ff6fae')
    ring = [(.66 + (.16 + .018 * math.cos(9 * t)) * math.cos(t), .34 + (.16 + .018 * math.cos(9 * t)) * math.sin(t))
            for t in [i / 180 * 2 * math.pi for i in range(180)]]
    frill = part('tricera-frill', poly(ring), None, ar, coll, layer=on(body, .58, .36) - .015, puff=.3,
                 mat=toy('frill-m', '#ffc93c', image=F.image('frill-d')))
    H = Paint(512, ar, bg=o)
    H.fill(Path().ellipse(.73, .38, .08, .04), lt, soft=.05)
    H.fill(Path().ellipse(.84, .46, .02, .012), '#ff7aa8', .7)
    H.stroke(Path().M(.78, .47).Q(.82, .49, .86, .46), .007, fw.INK, closed=False)
    head = part('tricera-head', Path().ellipse(.76, .42, .14, .1, .15), None, ar, coll, layer=on(frill, .74, .4) - .02,
                puff=.6, mat=toy('tricera-h', o, image=H.image('tricera-hd')))
    cream = toy('horn', '#fff3d6', rough=.35)
    for (x0, y0), (x1, y1), w in (((.74, .34), (.82, .14), .035), ((.82, .35), (.92, .17), .035), ((.87, .4), (.92, .32), .025)):
        hp = poly([(x0 - w, y0), (x1, y1), (x0 + w, y0 + .01)])
        part(f'tricera-horn{x0}', hp, None, ar, coll, layer=on(head, x0, y0) - .025, puff=.4, mat=cream)
    for x in (.3, .54):
        leg(f'tricera-near{x}', x, .5, .61, .09, o, ar, coll, on(body, x, .55) - .02)
    eye('tricera-eye', head, .76, .39, .028, coll)


EGG = {'blue': ('#e3f6ff', '#9fd8ff', '#3a8dde'), 'pink': ('#fff0f6', '#ffc2dc', '#e0479e'),
       'mint': ('#effff2', '#b6f0c4', '#2f9e60')}


def egg(v, coll):
    ar = 1.25
    a, b, s = EGG[v]
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.4, .35, .26, .3), a, soft=.2)
    for x, y, r in ((.36, .4, .06), (.62, .32, .045), (.66, .66, .07), (.34, .8, .05), (.52, .96, .04)):
        P.fill(Path().ellipse(x, y, r, r * .9), s, .85)
    part(f'egg-{v}', Path().M(.5, .08).C(.86, .08, .94, .74, .9, .86).C(.84, 1.2, .16, 1.2, .1, .86).C(.06, .74, .14, .08, .5, .08)
         .Z(), None, ar, coll, puff=.75, mat=toy(f'egg-{v}-m', b, rough=.35, coat=.5, image=P.image(f'egg-{v}-d')))


def palm(coll):
    ar = 1.3
    T = Paint(512, ar, bg='#9a6236')
    for k in range(14):
        y = .36 + k * .07
        T.stroke(Path().M(0, y).Q(.5, y + .03, 1, y), .022, '#c08a52', .8, closed=False)
    trunk = curve((.48, 1.3), (.5, 1.05), (.47, .8), (.52, .55), (.56, .36), n=48)
    inflate('palm-trunk', tube(trunk, .1, .075), toy('palm-trunk-m', '#9a6236', rough=.55, image=T.image('palm-trunk-d')), ar,
            layer=.03, puff=.4, coll=coll)
    G = Paint(512, ar, bg='#3fae44')
    G.fill(Path().ellipse(.56, .2, .5, .14), '#8ee06a', soft=.14)
    green = toy('palm-m', '#3fae44', rough=.45, image=G.image('palm-d'))
    for i, (ang, ln) in enumerate([(-2.8, .42), (-2.3, .44), (-1.7, .32), (-1.0, .4), (-.45, .46), (.25, .38), (2.75, .36)]):
        common.frond(f'palm-f{i}', (.56, .34), ang, ln, green, ar, coll, layer=-.005 * i)
    nut = toy('coconut', '#7a4a24', rough=.45)
    for x, y in ((.52, .38), (.6, .4), (.56, .43)):
        ball(f'palm-nut{x}', (x, .01, -y), .04, nut, coll)


def fern(coll):
    ar = .8
    G = Paint(512, ar, bg='#3fae4a')
    G.fill(Path().ellipse(.5, .2, .5, .3), '#4cc75a', soft=.2)
    mat = toy('fern-m', '#3fae4a', rough=.5, image=G.image('fern-d'))
    for i, (ang, ln) in enumerate([(-2.5, .42), (-2.05, .52), (-1.57, .55), (-1.1, .52), (-.65, .42)]):
        ca, sa = math.cos(ang), math.sin(ang)
        bend = .12 * (1 if ang < -1.57 else -1 if ang > -1.57 else 0)
        n = 60
        up, dn = [], []
        for k in range(n + 1):
            t = k / n
            w = .075 * math.sin(math.pi * min(t * 1.1, 1)) ** .6 * (.6 + .4 * abs(math.sin(t * 9 * math.pi)))
            x, y = ln * t, bend * t * t
            up.append((x, y - w))
            dn.append((x, y + w))
        pts = [(.5 + x * ca - y * sa, .72 + x * sa + y * ca) for x, y in up + dn[::-1]]
        inflate(f'fern-f{i}', poly(pts), mat, ar, layer=.01 * abs(i - 2), puff=.3, coll=coll)


def sprites():
    out = [
        sprite(SCENE, 'VOLCANO', 'volcano', .62, volcano, anchor=(.5, 1), px=1024, ground=True),
        sprite(SCENE, 'BRONTO', 'bronto', .72, bronto, anchor=(.5, .98), px=1024, faces='right'),
        sprite(SCENE, 'PTERO', 'ptero', .62, ptero, anchor=(.45, .42), faces='right', parts=ptero_parts()),
        sprite(SCENE, 'TRICERA', 'tricera', .66, tricera, anchor=(.5, .97), faces='right'),
    ]
    out += [sprite(SCENE, 'EGG', f'egg-{v}', 1.25, lambda c, v=v: egg(v, c), anchor=(.5, .97), variant=v) for v in EGG]
    out += [sprite(SCENE, 'PALM', 'palm', 1.3, palm, anchor=(.5, 1), px=1024, ground=True),
            sprite(SCENE, 'FERN', 'fern', .8, fern, anchor=(.5, .97))]
    return out
