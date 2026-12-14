"""Pirate Cove: ship, treasure chest, parrot (+ wing) (SHIP, CHEST, PARROT, PARROT_WING).
The crab (sea), dark palm (sunset) and gulls (sky's blue bird) are shared.
The ship's flag carries a star, not a skull: the cove is friendly."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, tube, curve, part, sprite, on, mix
from scenes2d.snow import star_path

SCENE = 'pirate'


def sail(name, x, y0, y1, w, coll, ar, layer):
    """A sail filled by the wind: bowed sides, a curved foot, red stripes."""
    P = Paint(512, ar, bg='#fffaf0')
    for k in (1, 3):
        P.fill(Path().M(x - w * 1.3, y0 + (y1 - y0) * k / 5).L(x + w * 1.3, y0 + (y1 - y0) * k / 5)
               .L(x + w * 1.3, y0 + (y1 - y0) * (k + 1) / 5).L(x - w * 1.3, y0 + (y1 - y0) * (k + 1) / 5).Z(), '#ff5a6a')
    P.fill(Path().ellipse(x + w * .6, (y0 + y1) / 2, w * .5, (y1 - y0) * .6), '#f0dcb0', .6, soft=.1)
    p = (Path().M(x - w, y0).Q(x, y0 + .02, x + w, y0).Q(x + w * 1.25, (y0 + y1) / 2, x + w * 1.1, y1)
         .Q(x, y1 + .04, x - w * 1.1, y1).Q(x - w * .95, (y0 + y1) / 2, x - w, y0).Z())
    return inflate(name, p, toy(name + '-m', '#fffaf0', rough=.5, image=P.image(name + '-d')), ar, layer=layer, puff=.4,
                   coll=coll)


def ship(coll):
    ar = 1.0
    wood = toy('mast', '#7a4a24', rough=.5)
    for x, top in ((.37, .12), (.63, .05)):
        inflate(f'ship-mast{x}', tube([(x, .7), (x, top)], .028), wood, ar, layer=.04, puff=.3, coll=coll)
    inflate('ship-bowsprit', tube([(.84, .64), (.99, .5)], .024), wood, ar, layer=.04, puff=.3, coll=coll)
    for x, y0, y1, w in ((.37, .17, .37, .12), (.37, .41, .64, .16), (.63, .1, .3, .11), (.63, .34, .62, .17)):
        sail(f'ship-sail{x}-{y0}', x, y0, y1, w, coll, ar, .02)
    F = Paint(256, ar, bg='#2b3a78')
    F.fill(star_path(.71, .1, .035, .016), '#ffd23f')
    part('ship-flag', Path().M(.63, .05).Q(.71, .03, .79, .06).L(.79, .15).Q(.71, .13, .63, .15).Z(), None, ar, coll,
         layer=.035, puff=.2, mat=toy('ship-flag-m', '#2b3a78', image=F.image('ship-flag-d')))
    # the little captain on deck, behind the rail
    skin = toy('capt-skin', '#ffd8c2', rough=.45)
    part('ship-capt-body', Path().ellipse(.2, .65, .045, .05), '#3cb4ff', ar, coll, layer=.03, puff=.5)
    C = Paint(256, ar, bg='#ffd8c2')
    face_decal(C, .2, .59, .017)
    head = part('ship-capt', Path().ellipse(.2, .585, .045, .045), None, ar, coll, layer=.02, puff=.7,
                mat=toy('capt-face', '#ffd8c2', rough=.45, image=C.image('capt-d')))
    eyes(head, .2, .58, .017, coll, r=.012)
    part('ship-capt-hat', Path().M(.14, .555).Q(.2, .5, .26, .555).Q(.2, .545, .14, .555).Z(), '#2b3a78', ar, coll,
         layer=on(head, .2, .55) - .015, puff=.3)
    H = Paint(1024, ar, bg='#9a5a26')
    for y in (.72, .76, .8, .84, .88):
        H.stroke(Path().M(0, y).Q(.5, y + .01, 1, y), .006, '#6b3a17', .7, closed=False)
    H.fill(Path().ellipse(.45, .7, .4, .03), '#c98a4e', .8, soft=.04)
    for x in (.3, .44, .58, .72):
        H.fill(Path().ellipse(x, .79, .03, .03), '#ffd23f')
        H.fill(Path().ellipse(x, .79, .021, .021), '#2a4e8a')
        H.fill(Path().ellipse(x - .006, .785, .008, .006), '#9fd8ff')
    hull = (Path().M(.04, .6).Q(.1, .66, .16, .68).L(.8, .68).Q(.9, .64, .96, .58).Q(.92, .86, .78, .92).L(.2, .92)
            .Q(.08, .84, .04, .6).Z())
    body = part('ship', hull, None, ar, coll, puff=.45, mat=toy('hull-m', '#9a5a26', image=H.image('hull-d')))
    rail = toy('rail', '#ffc93c', rough=.3, metal=.3)
    inflate('ship-rail', tube(curve((.04, .6), (.1, .665), (.16, .68), n=12) + [(.8, .68)] + curve((.8, .68), (.9, .64), (.96, .58), n=12)[1:],
                              .02), rail, ar, layer=on(body, .5, .69) - .01, puff=.3, coll=coll)


def chest(coll):
    ar = .85
    L = Paint(512, ar, bg='#8a4f22')
    L.fill(Path().ellipse(.4, .15, .3, .06), '#b8702f', soft=.08)
    for x in (.28, .72):
        L.fill(Path().M(x - .03, 0).L(x + .03, 0).L(x + .03, .5).L(x - .03, .5).Z(), '#ffc93c')
    part('chest-lid', Path().M(.14, .42).L(.14, .2).C(.14, .04, .86, .04, .86, .2).L(.86, .42).Z(), None, ar, coll, layer=.04,
         puff=.35, mat=toy('lid-m', '#8a4f22', image=L.image('lid-d')))
    gold = toy('coin', '#ffc93c', rough=.25, metal=.6, coat=.4)
    pile = Path().M(.16, .5).Q(.22, .36, .34, .38).Q(.42, .3, .52, .34).Q(.64, .3, .72, .38).Q(.82, .38, .84, .5).Z()
    pl = part('chest-coins', pile, None, ar, coll, layer=.02, puff=.4, mat=gold)
    for x, y in ((.3, .41), (.46, .36), (.6, .35), (.72, .41), (.38, .44), (.56, .42)):
        ball(f'chest-coin{x}', (x, on(pl, x, y) - .005, -y), (.03, .008, .03), gold, coll, seg=24)
    for x, y, col in ((.4, .4, '#ff3b5c'), (.58, .39, '#3cb4ff'), (.68, .44, '#4cd964')):
        ball(f'chest-gem{x}', (x, on(pl, x, y) - .01, -y), .028, toy(f'gem{col}', col, rough=.1, coat=1), coll)
    B = Paint(512, ar, bg='#9a5a26')
    for y in (.56, .64, .72):
        B.stroke(Path().M(0, y).L(1, y), .006, '#6b3a17', .7, closed=False)
    for x in (.28, .72):
        B.fill(Path().M(x - .03, .4).L(x + .03, .4).L(x + .03, .9).L(x - .03, .9).Z(), '#ffc93c')
    box = part('chest', Path().M(.12, .48).L(.88, .48).L(.88, .82).L(.12, .82).Z(), None, ar, coll, puff=.3, flat=.02,
               mat=toy('chest-m', '#9a5a26', image=B.image('chest-d')))
    K = Paint(256, ar, bg='#ffc93c')
    K.fill(Path().ellipse(.5, .57, .015, .015), '#5a3a10')
    K.fill(Path().M(.493, .57).L(.507, .57).L(.51, .61).L(.49, .61).Z(), '#5a3a10')
    part('chest-lock', Path().M(.44, .52).L(.56, .52).L(.56, .62).Q(.5, .66, .44, .62).Z(), None, ar, coll,
         layer=on(box, .5, .58) - .01, puff=.3, mat=toy('lock-m', '#ffc93c', rough=.25, metal=.6, image=K.image('lock-d')))


def parrot(coll):
    ar = .8
    for i, (col, pts) in enumerate([('#2b8bff', [(.3, .5), (.06, .7), (.02, .64), (.28, .42)]),
                                    ('#ff3b5c', [(.3, .46), (.0, .5), (.02, .44), (.3, .4)])]):
        a, b, c, d = pts
        part(f'parrot-tail{i}', Path().M(*a).Q((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .03, *b).Q(b[0] - .02, (b[1] + c[1]) / 2, *c)
             .Q((c[0] + d[0]) / 2, (c[1] + d[1]) / 2 - .02, *d).Z(), col, ar, coll, layer=.04 - i * .01, puff=.3)
    P = Paint(1024, ar, bg='#ff3b5c')
    P.fill(Path().ellipse(.44, .38, .2, .1), '#ff8a9a', soft=.12)
    P.fill(Path().ellipse(.54, .58, .2, .08), '#c8163a', .8, soft=.08)
    body = part('parrot', Path().ellipse(.48, .46, .26, .2, -.1), None, ar, coll, puff=.7,
                mat=toy('parrot-m', '#ff3b5c', image=P.image('parrot-d')))
    H = Paint(512, ar, bg='#ff3b5c')
    H.fill(Path().ellipse(.66, .24, .1, .06), '#ff8a9a', soft=.08)
    H.fill(Path().ellipse(.745, .32, .055, .05), '#ffffff')  # the bare face patch
    H.fill(Path().ellipse(.68, .38, .03, .018), '#ff8ab0', .7)
    head = part('parrot-head', Path().ellipse(.7, .32, .15, .15), None, ar, coll, layer=on(body, .62, .36) - .02, puff=.7,
                mat=toy('parrot-h', '#ff3b5c', image=H.image('parrot-hd')))
    part('parrot-beak', Path().M(.82, .25).Q(.99, .26, .92, .46).Q(.88, .38, .8, .38).Z(), '#ffc21a', ar, coll,
         layer=on(head, .82, .3) - .02, puff=.45, rough=.3)
    part('parrot-beak-low', Path().M(.8, .37).Q(.86, .37, .87, .42).Q(.82, .42, .8, .37).Z(), '#3b3558', ar, coll,
         layer=on(head, .8, .38) - .01, puff=.3)
    eye('parrot-eye', head, .745, .31, .034, coll, look=(.3, 0))
    org = toy('parrot-feet', '#8a8aa0', rough=.4)
    for x in (.44, .54):
        inflate(f'parrot-foot{x}', tube([(x, .62), (x + .01, .7)], .025), org, ar, layer=.03, puff=.25, coll=coll)


def parrot_wing(coll):
    ar = .7
    P = Paint(512, ar, bg='#3fbf4a')
    P.fill(Path().ellipse(.2, .5, .25, .2), '#ffd23f', soft=.14)
    P.fill(Path().ellipse(.9, .14, .3, .14), '#2b8bff', soft=.14)
    for k in range(4):
        x = .4 + k * .13
        P.stroke(Path().M(x, .52 - k * .05).Q(x + .1, .3 - k * .03, x + .2, .12 + k * .01), .01, '#1f7a2a', .5, closed=False)
    part('parrot-wing', Path().M(.12, .62).C(.2, .1, .7, .02, .96, .12).C(.8, .36, .6, .6, .12, .62).Z(), None, ar, coll,
         puff=.3, mat=toy('pwing-m', '#3fbf4a', image=P.image('pwing-d')))


def parrot_parts():
    return [dict(name='parrot-wing', model='PARROT_WING', file='2d/pirate/parrot-wing.webp', ar=.7, anchor=[.15, .85],
                 size=.62, at=[-.02, -.04], behind=True, rot=-.15, moves='flaps by sy', fit=False, build=parrot_wing)]


def sprites():
    return [sprite(SCENE, 'SHIP', 'ship', 1, ship, anchor=(.5, .84), px=1024, faces='right'),
            sprite(SCENE, 'CHEST', 'chest', .85, chest, anchor=(.5, .97), ground=True),
            sprite(SCENE, 'PARROT', 'parrot', .8, parrot, px=1024, faces='right', parts=parrot_parts())]
