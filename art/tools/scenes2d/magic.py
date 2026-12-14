"""Magic Kingdom: castle, fairy (+ wing), moon (CASTLE, FAIRY, FAIRY_WING, MOON).
The moon is shared with Spooky Night."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eyes, face_decal, tube, curve, part, sprite, on
from scenes2d.snow import star_path
from scenes2d import common

SCENE = 'magic'


def rect(x0, y0, x1, y1):
    return Path().M(x0, y0).L(x1, y0).L(x1, y1).L(x0, y1).Z()


def castle(coll):
    ar = .95
    W = Paint(1024, ar, bg='#fff3fa')
    W.fill(Path().ellipse(.5, 1.0, .6, .2), '#e9c3ef', .8, soft=.18)
    glow = '#ffd45e'
    for x, y, w, h in ((.13, .62, .035, .06), (.87, .62, .035, .06), (.32, .52, .03, .055), (.68, .52, .03, .055),
                       (.29, .76, .035, .06), (.71, .76, .035, .06)):  # arched windows
        W.fill(Path().M(x - w, y + h).L(x - w, y).Q(x - w, y - h * .9, x, y - h * .9).Q(x + w, y - h * .9, x + w, y)
               .L(x + w, y + h).Z(), glow)
    W.fill(Path().ellipse(.5, .4, .045, .045), glow)
    hx, hy, hr = .5, .402, .026
    W.fill(Path().M(hx, hy + hr).C(hx - hr * 1.6, hy, hx - hr * .9, hy - hr * 1.1, hx, hy - hr * .35)
           .C(hx + hr * .9, hy - hr * 1.1, hx + hr * 1.6, hy, hx, hy + hr).Z(), '#ff5fa2')
    walls = toy('castle-walls', '#fff3fa', rough=.5, image=W.image('castle-walls-d'))
    R = Paint(512, ar, bg='#6a5cff')
    R.fill(Path().ellipse(.4, .12, .5, .2), '#b9c8ff', soft=.2)
    roofs = toy('castle-roofs', '#8fa8ff', rough=.35, coat=.5, image=R.image('castle-roofs-d'))
    pink = toy('castle-flag', '#ff5fa2', rough=.4)
    pole = toy('castle-pole', '#c9a0e0', rough=.4)

    def tower(name, x0, x1, top, base, roof_h, layer):
        t = inflate(name, rect(x0, top, x1, base), walls, ar, layer=layer, puff=.35, flat=.02, coll=coll)
        cx, ov = (x0 + x1) / 2, (x1 - x0) * .14
        inflate(name + '-roof', Path().M(x0 - ov, top + .02).Q(cx - (x1 - x0) * .2, top - roof_h * .5, cx, top - roof_h)
                .Q(cx + (x1 - x0) * .2, top - roof_h * .5, x1 + ov, top + .02).Q(cx, top + .045, x0 - ov, top + .02).Z(),
                roofs, ar, layer=layer - .02, puff=.35, coll=coll)
        apex = top - roof_h
        inflate(name + '-pole', tube([(cx, apex + .01), (cx, apex - .06)], .012), pole, ar, layer=layer, puff=.2, coll=coll)
        inflate(name + '-flag', Path().M(cx, apex - .06).Q(cx + .04, apex - .07, cx + .07, apex - .045).Q(cx + .04, apex - .03, cx, apex - .03).Z(),
                pink, ar, layer=layer, puff=.2, coll=coll)
        return t

    tower('castle-centre', .4, .6, .3, .95, .26, .05)
    tower('castle-inner-l', .26, .38, .42, .95, .18, .04)
    tower('castle-inner-r', .62, .74, .42, .95, .18, .04)
    wall = Path().M(.18, .95).L(.18, .6)
    for k in range(7):  # crenels along the top
        x = .18 + k * .64 / 7
        wall.L(x + .02, .6).L(x + .02, .555).L(x + .07, .555).L(x + .07, .6)
    wall.L(.82, .6).L(.82, .95).Z()
    body = inflate('castle', wall, walls, ar, layer=.015, puff=.3, flat=.02, coll=coll)
    tower('castle-side-l', .06, .2, .5, .95, .22, 0.0)
    tower('castle-side-r', .8, .94, .5, .95, .22, 0.0)
    part('castle-door', Path().M(.43, .95).L(.43, .84).Q(.43, .78, .5, .78).Q(.57, .78, .57, .84).L(.57, .95).Z(), '#8a4a2a',
         ar, coll, layer=on(body, .5, .87) - .008, puff=.12)


def fairy(coll):
    ar = 1.1
    skin = toy('fairy-skin', '#ffd8c2', rough=.45)
    hair = toy('fairy-hair', '#ff8cc6', rough=.4, coat=.4)
    for d in (-1, 1):
        inflate(f'fairy-leg{d}', tube([(.5 + d * .05, .8), (.5 + d * .06, 1.0)], .045, .04), skin, ar, layer=.03, puff=.3,
                coll=coll)
        part(f'fairy-shoe{d}', Path().ellipse(.5 + d * .07, 1.02, .045, .025), '#b45cff', ar, coll, layer=.025, puff=.3)
    inflate('fairy-arm-back', tube([(.44, .5), (.35, .62)], .04, .035), skin, ar, layer=.03, puff=.3, coll=coll)
    part('fairy-hair-back', Path().ellipse(.5, .32, .17, .17), None, ar, coll, layer=.04, puff=.5, mat=hair)
    ball('fairy-bun', (.5, .02, -.12), .065, hair, coll)
    D = Paint(512, ar, bg='#e48cf0')
    D.fill(Path().ellipse(.5, .45, .2, .14), '#ffc2f4', soft=.14)
    D.fill(Path().ellipse(.5, .86, .26, .1), '#b45cff', soft=.12)
    for x, y in ((.42, .66), (.56, .72), (.48, .8), (.6, .6)):
        D.fill(star_path(x, y, .022, .01), '#ffffff', .9)
    part('fairy-dress', Path().M(.44, .42).L(.56, .42).Q(.62, .6, .7, .84).Q(.5, .9, .3, .84).Q(.38, .6, .44, .42).Z(), None,
         ar, coll, puff=.45, mat=toy('fairy-dress-m', '#e48cf0', rough=.45, image=D.image('fairy-dress-d')))
    H = Paint(512, ar, bg='#ffd8c2')
    face_decal(H, .5, .33, .05, cheek='#ff8aa8')
    head = part('fairy-head', Path().ellipse(.5, .3, .13, .13), None, ar, coll, layer=-.01, puff=.75,
                mat=toy('fairy-face', '#ffd8c2', rough=.45, image=H.image('fairy-face-d')))
    part('fairy-bangs', Path().M(.37, .29).C(.36, .14, .64, .14, .63, .29).Q(.58, .22, .5, .23).Q(.44, .22, .37, .29).Z(), None,
         ar, coll, layer=on(head, .5, .2) - .02, puff=.35, mat=hair)
    eyes(head, .5, .3, .05, coll, r=.035)
    inflate('fairy-arm', tube([(.56, .5), (.66, .46), (.74, .4)], .04, .035), skin, ar, layer=-.03, puff=.3, coll=coll)
    inflate('fairy-wand', tube([(.74, .41), (.84, .26)], .014), toy('wand', '#ffffff', rough=.3), ar, layer=-.035, puff=.2,
            coll=coll)
    part('fairy-star', star_path(.85, .22, .065, .03), '#ffd23f', ar, coll, layer=-.05, puff=.4, rough=.25)


def fairy_wing(coll):
    U = Paint(512, 1, bg='#d7f1ff')
    U.fill(Path().ellipse(.75, .2, .35, .25), '#ffffff', soft=.2)
    L = Paint(512, 1, bg='#ffd9f1')
    L.fill(Path().ellipse(.45, .8, .25, .2), '#ffffff', soft=.18)
    part('fairy-wing-up', Path().M(.05, .55).C(.1, .05, .85, -.05, .9, .25).C(.92, .45, .5, .55, .05, .55).Z(), None, 1, coll,
         puff=.25, mat=toy('fwing-u', '#d7f1ff', rough=.2, coat=.8, image=U.image('fwing-ud')))
    part('fairy-wing-low', Path().M(.05, .58).C(.3, .6, .7, .7, .62, .88).C(.5, 1, .1, .85, .05, .58).Z(), None, 1, coll,
         layer=.02, puff=.25, mat=toy('fwing-l', '#ffd9f1', rough=.2, coat=.8, image=L.image('fwing-ld')))


def fairy_parts():
    return [dict(name='fairy-wing', model='FAIRY_WING', file='2d/magic/fairy-wing.webp', ar=1, anchor=[0, .55], size=.83,
                 at=[-.067, -.067], behind=True, sx=-1, moves='flaps by sx (.4 to 1)', fit=False, build=fairy_wing,
                 outline='#7a6aa8')]


def sprites():
    return [sprite(SCENE, 'CASTLE', 'castle', .95, castle, anchor=(.5, .95), px=1024, ground=True, sunk=True),
            sprite(SCENE, 'FAIRY', 'fairy', 1.1, fairy, parts=fairy_parts()),
            sprite(SCENE, 'MOON', 'moon', 1, common.moon)]
