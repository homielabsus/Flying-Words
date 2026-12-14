"""Safari: acacia, giraffe, elephant, lion, monkey (ACACIA, GIRAFFE, ELEPHANT, LION, MONKEY).
Birds are the sky's."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, blobs, tube, curve, part, sprite, on, mix

SCENE = 'safari'


def leg(name, x, y0, y1, w, color, ar, coll, layer, hoof=None):
    p = Path().M(x - w / 2, y0).L(x + w / 2, y0).L(x + w / 2, y1 - w / 2).Q(x + w / 2, y1, x, y1).Q(x - w / 2, y1, x - w / 2,
                                                                                                    y1 - w / 2).Z()
    o = part(name, p, color, ar, coll, layer=layer, puff=.35)
    if hoof:
        part(name + '-hoof', Path().M(x - w / 2, y1 - w * .5).L(x + w / 2, y1 - w * .5).L(x + w / 2, y1 - w / 2)
             .Q(x + w / 2, y1, x, y1).Q(x - w / 2, y1, x - w / 2, y1 - w / 2).Z(), hoof, ar, coll, layer=layer - .01, puff=.3)
    return o


def acacia(coll):
    ar = .8
    bark = toy('acacia-bark', '#8a5a34', rough=.55)
    for pts, w in (([(.5, .8), (.5, .55), (.48, .4)], .07), ([(.5, .58), (.36, .42), (.28, .3)], .04),
                   ([(.5, .55), (.64, .4), (.72, .3)], .04)):
        inflate(f'acacia-b{pts[-1][0]}', tube(pts, w, w * .7), bark, ar, layer=.03, puff=.35, coll=coll)
    P = Paint(1024, ar, bg='#6aa83a')
    P.fill(Path().ellipse(.48, .1, .4, .08), '#a6d65a', soft=.1)
    P.fill(Path().ellipse(.5, .32, .5, .05), '#3f7a22', .8, soft=.06)
    crown = [(.5, .2, .34, .1), (.24, .25, .2, .075), (.76, .25, .2, .075), (.5, .13, .2, .07)]
    for i, (x, y, rx, ry) in enumerate(crown):
        part(f'acacia-crown{i}', Path().ellipse(x, y, rx, ry), None, ar, coll, layer=-.005 * i, puff=.45,
             mat=toy('acacia-m', '#6aa83a', rough=.5, image=P.image('acacia-d')))


def giraffe(coll):
    ar = 1.5
    y, sp = '#ffd166', '#c8742a'
    for x in (.3, .56):
        leg(f'giraffe-far{x}', x, .98, 1.46, .07, '#f0b84a', ar, coll, .05, hoof='#6b3a17')
    inflate('giraffe-tail', tube([(.2, .92), (.16, 1.04), (.13, 1.14)], .018), toy('gtail', '#e0a040'), ar, layer=.04,
            puff=.25, coll=coll)
    ball('giraffe-tuft', (.13, .03, -1.17), (.025, .02, .04), toy('tuft', '#6b3a17', rough=.6), coll)
    P = Paint(1024, ar, bg=y)
    P.fill(Path().ellipse(.4, .9, .2, .08), '#ffe6a0', soft=.1)
    for x, yy, r in ((.3, .95, .05), (.44, .92, .055), (.56, 1.0, .045), (.36, 1.06, .04), (.5, 1.08, .035), (.64, .9, .04),
                     (.66, .7, .035), (.72, .56, .03), (.74, .44, .025), (.7, .82, .03), (.26, 1.04, .03)):
        P.fill(Path().M(x, yy - r).Q(x + r * 1.2, yy - r * .8, x + r, yy + r * .3).Q(x + r * .2, yy + r * 1.1, x - r * .8, yy + r * .6)
               .Q(x - r * 1.2, yy - r * .4, x, yy - r).Z(), sp)
    body = part('giraffe', Path().M(.2, .95).C(.2, .78, .5, .8, .58, .84).L(.7, .34).L(.84, .38).C(.8, .7, .78, .9, .7, 1.04)
                .C(.6, 1.14, .24, 1.14, .2, .95).Z(), None, ar, coll, puff=.55, mat=toy('giraffe-m', y, image=P.image('giraffe-d')))
    for x in (.36, .64):
        leg(f'giraffe-near{x}', x, 1.02, 1.49, .075, y, ar, coll, on(body, x, 1.05) - .02, hoof='#6b3a17')
    knob = toy('ossicone', '#c8742a', rough=.4)
    for x in (.74, .82):
        inflate(f'giraffe-oss{x}', tube([(x, .26), (x - .005, .15)], .022), toy('oss', '#f0b84a'), ar, layer=.03, puff=.25,
                coll=coll)
        ball(f'giraffe-knob{x}', (x - .005, .02, -.14), .025, knob, coll)
    part('giraffe-ear', Path().ellipse(.69, .27, .045, .022, -.5), '#f0b84a', ar, coll, layer=.025, puff=.3)
    H = Paint(512, ar, bg=y)
    H.fill(Path().ellipse(.9, .35, .05, .045), '#ffe6c0')
    H.fill(Path().ellipse(.93, .34, .008, .006), '#6b3a17')
    H.fill(Path().ellipse(.81, .37, .02, .012), '#ff8aa0', .7)
    head = part('giraffe-head', Path().ellipse(.82, .31, .12, .085, .25), None, ar, coll, layer=on(body, .77, .38) - .02,
                puff=.6, mat=toy('giraffe-h', y, image=H.image('giraffe-hd')))
    eye('giraffe-eye', head, .8, .29, .028, coll)


def elephant(coll):
    ar = .84
    lt, b, e = '#c3cde6', '#8f9cc0', '#5f6b90'
    for x in (.26, .56):
        leg(f'elephant-far{x}', x, .52, .8, .1, mix(b, e, .3), ar, coll, .05)
    inflate('elephant-tail', tube([(.1, .4), (.06, .5)], .016), toy('etail', b), ar, layer=.04, puff=.25, coll=coll)
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.38, .32, .24, .1), lt, soft=.14)
    P.fill(Path().ellipse(.44, .62, .26, .06), e, .6, soft=.08)
    body = part('elephant', Path().ellipse(.4, .44, .31, .24), None, ar, coll, puff=.65, mat=toy('elephant-m', b, image=P.image('elephant-d')))
    for x in (.2, .5):
        leg(f'elephant-near{x}', x, .56, .82, .11, b, ar, coll, on(body, x, .6) - .02)
    trunk = curve((.82, .42), (.9, .5), (.9, .6), (.94, .66), n=24)
    H = Paint(512, ar, bg=b)
    H.fill(Path().ellipse(.66, .26, .12, .08), lt, soft=.1)
    H.fill(Path().ellipse(.7, .44, .03, .018), '#ff8aa8', .7)
    head = part('elephant-head', Path().ellipse(.7, .36, .2, .2), None, ar, coll, layer=on(body, .6, .38) - .03, puff=.65,
                mat=toy('elephant-h', b, image=H.image('elephant-hd')))
    inflate('elephant-trunk', tube(trunk, .07, .045), toy('etrunk', b), ar, layer=on(head, .82, .44) - .02, puff=.4, coll=coll)
    part('elephant-trunk-tip', Path().ellipse(.945, .665, .03, .02), mix(b, e, .3), ar, coll, layer=on(head, .82, .44) - .04,
         puff=.3)
    E = Paint(512, ar, bg=b)
    E.fill(Path().ellipse(.55, .34, .08, .14), '#ffb8cc', soft=.04)
    part('elephant-ear', Path().ellipse(.55, .34, .12, .19), None, ar, coll, layer=on(head, .58, .34) - .04, puff=.35,
         mat=toy('elephant-ear-m', b, image=E.image('elephant-ear-d')))
    part('elephant-tusk', Path().M(.78, .46).Q(.82, .56, .88, .57).Q(.84, .52, .83, .46).Z(), '#fffaf0', ar, coll,
         layer=on(head, .8, .48) - .03, puff=.35)
    eye('elephant-eye', head, .76, .32, .03, coll)


def lion(coll):
    ar = .78
    y, d = '#ffc85c', '#f2a93b'
    for x in (.24, .5):
        leg(f'lion-far{x}', x, .56, .74, .08, d, ar, coll, .05)
    inflate('lion-tail', tube(curve((.16, .5), (.06, .44), (.05, .26), n=20), .022), toy('ltail', y), ar, layer=.04, puff=.25,
            coll=coll)
    ball('lion-tuft', (.05, .03, -.22), .035, toy('mane', '#d9792b', rough=.55), coll)
    P = Paint(512, ar, bg=y)
    P.fill(Path().ellipse(.36, .44, .2, .06), '#ffe0a0', soft=.08)
    body = part('lion', Path().ellipse(.38, .5, .25, .15), None, ar, coll, puff=.6, mat=toy('lion-m', y, image=P.image('lion-d')))
    for x in (.18, .44):
        leg(f'lion-near{x}', x, .58, .755, .085, y, ar, coll, on(body, x, .6) - .02)
    puffs = [(.7 + .17 * math.cos(t), .36 + .17 * math.sin(t), .075) for t in [k / 10 * 2 * math.pi for k in range(10)]]
    M = Paint(512, ar, bg='#d9792b')
    M.fill(Path().ellipse(.66, .28, .14, .1), '#f0a050', soft=.1)
    mane = part('lion-mane', blobs(puffs + [(.7, .36, .17)], .7, .36), None, ar, coll, layer=on(body, .58, .42) - .02, puff=.45,
                mat=toy('mane-m', '#d9792b', rough=.55, image=M.image('mane-d')))
    for x in (.58, .82):
        part(f'lion-ear{x}', Path().ellipse(x, .23, .045, .045), y, ar, coll, layer=on(mane, x, .25) - .01, puff=.4)
    H = Paint(512, ar, bg=y)
    H.fill(Path().ellipse(.7, .45, .07, .05), '#fff0d0')
    H.fill(Path().M(.68, .41).L(.72, .41).Q(.7, .44, .68, .41).Z(), '#a8521c')
    H.stroke(Path().M(.67, .46).Q(.7, .48, .73, .46), .006, '#6b3a17', closed=False)
    H.fill(Path().ellipse(.6, .42, .025, .015), '#ff8aa0', .6)
    H.fill(Path().ellipse(.8, .42, .025, .015), '#ff8aa0', .6)
    head = part('lion-head', Path().ellipse(.7, .37, .15, .15), None, ar, coll, layer=on(mane, .7, .36) - .03, puff=.6,
                mat=toy('lion-h', y, image=H.image('lion-hd')))
    eyes(head, .7, .34, .055, coll, r=.03)


def monkey(coll):
    ar = 1.25
    br, dk, skin = '#a8713f', '#7a4a26', '#f6d3a8'
    fur = toy('monkey-fur', br, rough=.5)
    inflate('monkey-arm-up', tube([(.5, .04), (.5, .34)], .06, .055), fur, ar, layer=.03, puff=.3, coll=coll)
    inflate('monkey-tail', tube(curve((.42, .78), (.24, .86), (.2, 1.0), (.3, 1.1), n=30) + curve((.3, 1.1), (.34, 1.14), (.26, 1.13), n=8)[1:],
                                .03, .022), fur, ar, layer=.04, puff=.25, coll=coll)
    for x0, x1 in ((.44, .47), (.56, .63)):
        inflate(f'monkey-leg{x0}', tube([(x0, .78), (x1, 1.0)], .055, .05), fur, ar, layer=.02, puff=.3, coll=coll)
        part(f'monkey-foot{x0}', Path().ellipse(x1, 1.04, .05, .03), skin, ar, coll, layer=.015, puff=.3)
    B = Paint(512, ar, bg=br)
    B.fill(Path().ellipse(.5, .7, .1, .13), skin)
    body = part('monkey-body', Path().ellipse(.5, .66, .17, .2), None, ar, coll, layer=.01, puff=.55,
                mat=toy('monkey-b', br, image=B.image('monkey-bd')))
    inflate('monkey-arm', tube(curve((.6, .56), (.72, .52), (.8, .4), n=16), .055, .05), fur, ar, layer=on(body, .62, .56) - .02,
            puff=.3, coll=coll)
    part('monkey-banana', Path().M(.78, .26).Q(.92, .3, .9, .44).Q(.86, .38, .8, .34).Q(.76, .3, .78, .26).Z(), '#ffd23f', ar,
         coll, layer=on(body, .62, .56) - .05, puff=.35, rough=.35)
    for x in (.32, .68):
        E = Paint(256, ar, bg=br)
        E.fill(Path().ellipse(x, .36, .045, .045), '#ffb8a0')
        part(f'monkey-ear{x}', Path().ellipse(x, .36, .07, .07), None, ar, coll, layer=.02, puff=.4,
             mat=toy(f'mear{x}', br, image=E.image(f'mear-d{x}')))
    H = Paint(512, ar, bg=br)
    H.fill(Path().M(.5, .5).C(.36, .5, .34, .34, .42, .32).Q(.5, .36, .58, .32).C(.66, .34, .64, .5, .5, .5).Z(), skin)
    face_decal(H, .5, .44, .05, ink='#3a2010')
    head = part('monkey-head', Path().ellipse(.5, .38, .17, .17), None, ar, coll, puff=.6,
                mat=toy('monkey-h', br, image=H.image('monkey-hd')))
    eyes(head, .5, .37, .05, coll, r=.036)


def sprites():
    return [sprite(SCENE, 'ACACIA', 'acacia', .8, acacia, anchor=(.5, 1), ground=True),
            sprite(SCENE, 'GIRAFFE', 'giraffe', 1.5, giraffe, anchor=(.45, .995), px=1024, faces='right', ground=True),
            sprite(SCENE, 'ELEPHANT', 'elephant', .84, elephant, anchor=(.5, .96), faces='right', ground=True),
            sprite(SCENE, 'LION', 'lion', .78, lion, anchor=(.5, .995), faces='right', ground=True),
            sprite(SCENE, 'MONKEY', 'monkey', 1.25, monkey, anchor=(.5, .03))]
