"""Toy Train: engine, wagons (teddy, balls, presents), wheel (ENGINE, WAGON, WHEEL).
Trees and birds are the sky's. Wheels are separate sprites that the code places and spins.
The engine's face is on the side of its boiler."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, tube, part, sprite, on, mix

SCENE = 'train'


def rect(x0, y0, x1, y1, r=0.0):
    if not r:
        return Path().M(x0, y0).L(x1, y0).L(x1, y1).L(x0, y1).Z()
    return (Path().M(x0 + r, y0).L(x1 - r, y0).Q(x1, y0, x1, y0 + r).L(x1, y1 - r).Q(x1, y1, x1 - r, y1).L(x0 + r, y1)
            .Q(x0, y1, x0, y1 - r).L(x0, y0 + r).Q(x0, y0, x0 + r, y0).Z())


def engine(coll):
    ar = .8
    dark = '#3b3558'
    part('engine-chimney', Path().M(.68, .32).L(.7, .16).L(.64, .08).L(.86, .08).L(.8, .16).L(.82, .32).Z(), dark, ar, coll,
         layer=.04, puff=.35, rough=.35)
    C = Paint(512, ar, bg='#2463eb')
    C.fill(Path().ellipse(.2, .3, .14, .12), '#4d8dff', soft=.1)
    C.fill(rect(.14, .28, .32, .44, .02), '#bfe8ff')
    C.fill(Path().ellipse(.19, .32, .03, .025), '#ffffff', .8)
    cab = part('engine-cab', rect(.08, .2, .38, .63, .02), None, ar, coll, layer=.02, puff=.35, flat=.02,
               mat=toy('cab-m', '#2463eb', image=C.image('cab-d')))
    part('engine-roof', rect(.04, .12, .42, .21, .03), '#ffc21a', ar, coll, layer=.0, puff=.35)
    B = Paint(1024, ar, bg='#ff3b5c')
    B.fill(Path().ellipse(.6, .38, .28, .05), '#ff7a8a', soft=.06)
    B.fill(Path().ellipse(.62, .6, .26, .03), '#c8163a', soft=.04)
    for x in (.5, .64):
        B.fill(rect(x - .02, .3, x + .02, .64), '#ffc21a')
    B.fill(Path().ellipse(.86, .49, .025, .015), '#ff9ab8', .8)
    B.stroke(Path().M(.76, .52).Q(.8, .55, .84, .52), .008, fw.INK, closed=False)
    boiler = part('engine', Path().M(.38, .32).L(.82, .32).Q(.88, .32, .88, .47).Q(.88, .62, .82, .62).L(.38, .62).Z(), None,
                  ar, coll, layer=.03, puff=.55, mat=toy('boiler-m', '#ff3b5c', rough=.35, coat=.5, image=B.image('boiler-d')))
    eye('engine-eye', boiler, .8, .44, .035, coll)
    ball('engine-bell', (.57, .03, -.32), (.06, .05, .05), toy('bell', '#ffc21a', rough=.25, metal=.6), coll)
    part('engine-base', rect(.06, .62, .9, .7, .02), dark, ar, coll, layer=-.01, puff=.3)
    part('engine-cow', Path().M(.88, .56).L(.99, .74).L(.86, .74).Z(), '#ffc21a', ar, coll, layer=.0, puff=.3)


WAGON = {'yellow': ('#fff3a0', '#ffc21a', '#a87a00'), 'green': ('#b6f0a0', '#3fbf4a', '#1f7a2a'),
         'purple': ('#e2c8ff', '#9b5cff', '#5b21b6')}


def load(v, ar, coll):
    if v == 'yellow':  # a teddy riding along
        fur = toy('teddy', '#c98a4e', rough=.55)
        for d in (-1, 1):
            ball(f'teddy-ear{d}', (.5 + d * .11, .03, -.1), (.05, .03, .05), fur, coll)
        T = Paint(512, ar, bg='#c98a4e')
        T.fill(Path().ellipse(.5, .27, .06, .045), '#f2d0a0')
        T.fill(Path().ellipse(.5, .25, .02, .014), '#3a2010')
        face_decal(T, .5, .27, .045, ink='#3a2010', smile=.7)
        head = part('teddy', Path().ellipse(.5, .22, .14, .14), None, ar, coll, layer=.04, puff=.7,
                    mat=toy('teddy-h', '#c98a4e', rough=.55, image=T.image('teddy-d')))
        eyes(head, .5, .2, .045, coll, r=.028)
    elif v == 'green':  # beach balls
        for i, (x, y, r, col) in enumerate([(.3, .26, .1, '#ff5fa2'), (.52, .22, .12, '#3cb4ff'), (.72, .27, .09, '#ffd23f'),
                                            (.42, .12, .08, '#b45cff')]):
            P = Paint(256, ar, bg=col)
            P.fill(Path().ellipse(x, y, r * .3, r), '#ffffff')
            P.fill(Path().ellipse(x - r * .35, y - r * .4, r * .2, r * .14), '#ffffff', .6, soft=.03)
            part(f'ball{i}', Path().ellipse(x, y, r, r), None, ar, coll, layer=.03 + (.02 if i == 3 else 0), puff=.9,
                 mat=toy(f'ball-m{i}', col, rough=.3, coat=.5, image=P.image(f'ball-d{i}')))
    else:  # presents
        for i, (x, y, s, col) in enumerate([(.2, .14, .22, '#ff4d6d'), (.5, .06, .26, '#3ddc84'), (.72, .18, .18, '#ffd23f')]):
            P = Paint(256, ar, bg=col)
            rib = '#ffffff'
            P.fill(rect(x + s * .42, 0, x + s * .58, 1), rib)
            P.fill(rect(0, y + s * .42, 1, y + s * .58), rib)
            part(f'present{i}', rect(x, y, x + s, y + s, .015), None, ar, coll, layer=.03 + .005 * i, puff=.35, flat=.01,
                 mat=toy(f'present-m{i}', col, image=P.image(f'present-d{i}')))


def wagon(v, coll):
    ar = .8
    a, b, e = WAGON[v]
    load(v, ar, coll)
    P = Paint(512, ar, bg=b)
    P.fill(Path().ellipse(.4, .4, .3, .05), a, soft=.06)
    for y in (.44, .54):
        P.stroke(Path().M(0, y).L(1, y), .012, e, .6, closed=False)
    part(f'wagon-{v}', Path().M(.06, .34).L(.94, .34).L(.9, .64).L(.1, .64).Z(), None, ar, coll, puff=.35, flat=.02,
         mat=toy(f'wagon-{v}-m', b, image=P.image(f'wagon-{v}-d')))
    part(f'wagon-{v}-base', rect(.08, .63, .92, .7, .02), '#3b3558', ar, coll, layer=-.01, puff=.3)
    part(f'wagon-{v}-hook', rect(.9, .655, .99, .685, .01), '#3b3558', ar, coll, layer=.01, puff=.25)


def wheel(coll):
    dark = toy('wheel-rim', '#3b3558', rough=.35)
    rim = part('wheel', Path().ellipse(.5, .5, .45, .45), None, 1, coll, layer=.02, puff=.35, mat=dark)
    P = Paint(256, 1, bg='#ffc21a')
    P.fill(Path().ellipse(.45, .42, .2, .16), '#ffe27a', soft=.1)
    inner = part('wheel-disc', Path().ellipse(.5, .5, .36, .36), None, 1, coll, layer=on(rim, .5, .5) - .005, puff=.25,
                 mat=toy('wheel-m', '#ffc21a', image=P.image('wheel-d')))
    for k in range(4):  # four spokes, eight ends
        a = k / 4 * math.pi
        inflate(f'wheel-spoke{k}', tube([(.5 - .34 * math.cos(a), .5 - .34 * math.sin(a)), (.5 + .34 * math.cos(a), .5 + .34 * math.sin(a))],
                                        .05), dark, 1, layer=on(inner, .5, .5) - .01, puff=.25, coll=coll)
    ball('wheel-hub', (.5, on(inner, .5, .5) - .04, -.5), .11, toy('hub', '#ff3b5c', rough=.3, coat=.5), coll)


def sprites():
    out = [sprite(SCENE, 'ENGINE', 'engine', .8, engine, anchor=(.5, 1.05), px=1024, faces='right')]
    out += [sprite(SCENE, 'WAGON', f'wagon-{v}', .8, lambda c, v=v: wagon(v, c), anchor=(.5, 1.05), px=1024, variant=v)
            for v in WAGON]
    out += [sprite(SCENE, 'WHEEL', 'wheel', 1, wheel, px=256)]
    return out
