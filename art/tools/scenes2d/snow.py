"""Snow Day: pine (near, far), cabin, snowman, penguin, snowflake
(PINE, CABIN, SNOWMAN, PENGUIN, FLAKE)."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, tube, curve, part, sprite, on, mix

SCENE = 'snow'
PINE = {'near': ('#4cc779', '#16804a', '#ffffff'), 'far': ('#8fd6b6', '#4a9f86', '#f2f8ff')}


def star_path(cx, cy, ro, ri, n=5, k=1.2, rot=0.0, m=300):
    pts = []
    for i in range(m):
        t = i / m * 2 * math.pi
        r = ri + (ro - ri) * ((1 + math.cos(n * t)) / 2) ** k
        pts.append((cx + r * math.sin(t + rot), cy - r * math.cos(t + rot)))
    p = Path()
    p.subs.append(pts)
    return p


def pine(v, coll):
    ar = 1.3
    a, b, snow = PINE[v]
    part(f'pine-{v}-trunk', Path().M(.44, 1.32).L(.45, 1.05).L(.55, 1.05).L(.56, 1.32).Z(), '#7a4a2c', ar, coll,
         layer=.06, puff=.3)
    for i, (y, wd, ht) in enumerate([(.86, .46, .42), (.58, .38, .4), (.32, .28, .36)]):
        p = Path().M(.5, y - ht).Q(.5 + wd * .45, y - ht * .4, .5 + wd, y + .09)
        for k in range(4):
            x = .5 + wd - (k + .5) * wd / 2
            p.Q(x, y + .17, x - wd / 4, y + .1)
        p.Q(.5 - wd * .45, y - ht * .4, .5, y - ht)
        P = Paint(512, ar, bg=b)
        P.fill(Path().ellipse(.5 - wd * .4, y - ht * .1, wd * .55, ht * .7), a, soft=.12)
        tier = part(f'pine-{v}-t{i}', p, None, ar, coll, layer=.04 - i * .02, puff=.4,
                    mat=toy(f'pine-{v}-m{i}', b, rough=.5, image=P.image(f'pine-{v}-d{i}')))
        cap = (Path().M(.5, y - ht - .01).Q(.5 + wd * .3, y - ht * .7, .5 + wd * .52, y - ht * .46)
               .Q(.5 + wd * .32, y - ht * .36, .5 + wd * .18, y - ht * .46).Q(.5, y - ht * .32, .5 - wd * .18, y - ht * .46)
               .Q(.5 - wd * .32, y - ht * .36, .5 - wd * .52, y - ht * .46).Q(.5 - wd * .3, y - ht * .7, .5, y - ht - .01))
        part(f'pine-{v}-snow{i}', cap, snow, ar, coll, layer=on(tier, .5, y - ht * .5) - .01, puff=.3, rough=.5)
    part(f'pine-{v}-star', star_path(.5, .07, .065, .03), '#ffd23f', ar, coll, layer=-.06, puff=.3, rough=.3)


def cabin(coll):
    ar = .9
    L = Paint(512, ar, bg='#b8743e')
    for k, y in enumerate([.45 + .07 * i for i in range(7)]):
        L.fill(Path().M(0, y).L(1, y).L(1, y + .065).L(0, y + .065).Z(), ('#c9824a', '#a8673a')[k % 2])
    part('cabin-wall', Path().M(.14, .42).L(.86, .42).L(.86, .9).L(.14, .9).Z(), None, ar, coll, layer=.03, puff=.2,
         flat=.03, mat=toy('cabin-wall-m', '#b8743e', rough=.55, image=L.image('cabin-wall-d')))
    part('cabin-chimney', Path().M(.64, .14).L(.74, .14).L(.74, .36).L(.64, .36).Z(), '#9a5a3a', ar, coll, layer=.05, puff=.25)
    part('cabin-chimney-snow', Path().ellipse(.69, .13, .075, .032), '#ffffff', ar, coll, layer=.02, puff=.3)
    part('cabin-roof', Path().M(.05, .47).L(.5, .1).L(.95, .47).Z(), '#b0503a', ar, coll, layer=.02, puff=.25)
    snow = (Path().M(.02, .5).Q(.02, .42, .1, .42).L(.5, .06).L(.9, .42).Q(.98, .42, .98, .5).Q(.9, .47, .86, .52)
            .Q(.8, .46, .72, .5).L(.5, .22).L(.28, .5).Q(.2, .46, .14, .52).Q(.1, .47, .02, .5))
    part('cabin-snow', snow, '#ffffff', ar, coll, layer=-.01, puff=.25, rough=.5)
    for x in (.22, .6):
        W = Paint(256, ar, bg='#ffd45e')
        W.fill(Path().ellipse(x + .09, .62, .08, .07), '#fff6c0', soft=.06)
        part(f'cabin-win{x}', Path().M(x, .55).L(x + .18, .55).L(x + .18, .71).L(x, .71).Z(), None, ar, coll, layer=-.02,
             puff=.08, mat=toy(f'win-m{x}', '#ffd45e', emit='#ffc23a', emit_strength=.8, image=W.image(f'win-d{x}')))
        wood = toy('frame', '#5a2e12', rough=.5)
        inflate(f'cabin-win-v{x}', tube([(x + .09, .56), (x + .09, .7)], .016), wood, ar, layer=-.04, puff=.15, coll=coll)
        inflate(f'cabin-win-h{x}', tube([(x + .01, .63), (x + .17, .63)], .016), wood, ar, layer=-.04, puff=.15, coll=coll)
    part('cabin-door', Path().M(.42, .9).L(.42, .68).Q(.5, .58, .58, .68).L(.58, .9).Z(), '#7a3e1a', ar, coll, layer=-.02, puff=.15)
    ball('cabin-knob', (.55, -.06, -.79), .014, toy('knob', '#ffd23f', rough=.3), coll)


def snowman(coll):
    ar = 1.4
    stick = toy('stick', '#7a4a2c', rough=.6)
    for d in (-1, 1):
        inflate(f'snowman-arm{d}', tube([(.5 + d * .18, .8), (.5 + d * .32, .7), (.5 + d * .45, .58)], .032, .022),
                stick, ar, layer=.06, puff=.25, coll=coll)
        inflate(f'snowman-twig{d}', tube([(.5 + d * .38, .64), (.5 + d * .45, .66)], .02), stick, ar, layer=.06, puff=.2, coll=coll)
    snow = toy('snow', '#f4f8ff', rough=.5, coat=.2)
    balls = []
    for i, (y, r) in enumerate([(1.13, .29), (.77, .22), (.45, .175)]):
        P = Paint(512, ar, bg='#f4f8ff')
        P.fill(Path().ellipse(.5, y + r * .75, r * .9, r * .35), '#c4d6f2', .8, soft=.08)
        balls.append(part(f'snowman-b{i}', Path().ellipse(.5, y, r, r), None, ar, coll, layer=.04 - i * .02, puff=.85,
                          mat=toy(f'snow-m{i}', '#f4f8ff', rough=.5, image=P.image(f'snow-d{i}'))))
    coal = toy('coal', '#3b2448', rough=.3, coat=.5)
    for y in (.7, .8, .9):
        ball(f'snowman-btn{y}', (.5, on(balls[1] if y < .95 else balls[0], .5, y) - .005, -y), .022, coal, coll)
    red = toy('scarf', '#ff4d6d', rough=.5)
    part('snowman-scarf', Path().M(.33, .56).Q(.5, .64, .67, .56).L(.68, .64).Q(.5, .72, .32, .64).Z(), None, ar, coll,
         layer=on(balls[1], .5, .62) - .03, puff=.3, mat=red)
    part('snowman-scarf-tail', Path().M(.58, .62).L(.67, .87).L(.57, .88).L(.53, .64).Z(), None, ar, coll,
         layer=on(balls[1], .6, .75) - .03, puff=.25, mat=red)
    head = balls[2]
    part('snowman-nose', Path().M(.5, .45).Q(.6, .46, .67, .485).Q(.6, .5, .5, .5).Z(), '#ff8a1c', ar, coll,
         layer=on(head, .5, .47) - .03, puff=.35, rough=.4)
    eyes(head, .5, .4, .065, coll, r=.042)
    P = Paint(256, ar, bg='#2f7fe0')
    P.fill(Path().M(0, .28).L(1, .28).L(1, .33).L(0, .33).Z(), '#ff5fa2')
    part('snowman-hat', Path().M(.37, .32).Q(.36, .15, .5, .13).Q(.64, .15, .63, .32).Z(), None, ar, coll,
         layer=on(head, .5, .31) - .01, puff=.4, mat=toy('hat-m', '#2f7fe0', image=P.image('hat-d')))
    part('snowman-brim', Path().ellipse(.5, .325, .17, .028), '#1f5bb8', ar, coll, layer=on(head, .5, .32) - .03, puff=.3)
    ball('snowman-pom', (.5, -.04, -.12), .045, toy('pom', '#ffffff', rough=.6), coll)


def penguin(coll):
    ar = 1.2
    navy = '#2e3866'
    for d in (-1, 1):
        part(f'penguin-foot{d}', Path().ellipse(.5 + d * .12, 1.1, .1, .045), '#ffa01c', ar, coll, layer=-.02, puff=.3)
        part(f'penguin-flipper{d}', Path().ellipse(.5 + d * .3, .7, .07, .2, d * -.4), navy, ar, coll, layer=.05, puff=.35)
    P = Paint(1024, ar, bg=navy)
    P.fill(Path().ellipse(.42, .42, .16, .2), '#4a5a96', .9, soft=.12)
    P.fill(Path().ellipse(.5, .78, .22, .32), '#ffffff', soft=.015)
    P.fill(Path().ellipse(.5, .78, .2, .3), '#f4f7ff', soft=.03)
    P.fill(Path().ellipse(.5, .37, .19, .13), '#ffffff', soft=.015)  # a light face patch
    face_decal(P, .5, .36, .1, smile=.6)
    body = part('penguin', Path().ellipse(.5, .66, .32, .44), None, ar, coll, puff=.7,
                mat=toy('penguin-m', navy, image=P.image('penguin-d')))
    eyes(body, .5, .34, .095, coll, r=.06)
    part('penguin-beak', Path().M(.45, .43).Q(.5, .41, .55, .43).Q(.52, .48, .5, .5).Q(.48, .48, .45, .43).Z(), '#ffb020',
         ar, coll, layer=on(body, .5, .45) - .02, puff=.3)
    red = toy('pscarf', '#ff4d6d', rough=.5)
    part('penguin-scarf', Path().M(.2, .5).Q(.5, .6, .8, .5).L(.8, .58).Q(.5, .68, .2, .58).Z(), None, ar, coll,
         layer=on(body, .5, .56) - .03, puff=.3, mat=red)
    part('penguin-scarf-tail', Path().M(.66, .56).L(.75, .76).L(.64, .76).L(.6, .58).Z(), None, ar, coll,
         layer=on(body, .66, .66) - .03, puff=.25, mat=red)


def flake(coll):
    ice = toy('flake-m', '#ffffff', rough=.3, coat=.6, emit='#e8f4ff', emit_strength=.3)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)

        def T(x, y):
            return .5 + x * ca - y * sa, .5 + x * sa + y * ca
        inflate(f'flake-arm{k}', tube([T(0, 0), T(0, -.4)], .07, .05), ice, 1, puff=.25, coll=coll)
        for d in (-1, 1):
            inflate(f'flake-br{k}{d}', tube([T(0, -.2), T(d * .1, -.3)], .05), ice, 1, puff=.2, coll=coll)
    ball('flake-mid', (.5, -.02, -.5), .08, ice, coll)


def sprites():
    out = [sprite(SCENE, 'PINE', f'pine-{v}', 1.3, lambda c, v=v: pine(v, c), anchor=(.5, 1), variant=v, ground=True)
           for v in PINE]
    out += [
        sprite(SCENE, 'CABIN', 'cabin', .9, cabin, anchor=(.5, .9)),
        sprite(SCENE, 'SNOWMAN', 'snowman', 1.4, snowman, anchor=(.5, 1), ground=True),
        sprite(SCENE, 'PENGUIN', 'penguin', 1.2, penguin, anchor=(.5, .97), faces='front'),
        sprite(SCENE, 'FLAKE', 'flake', 1, flake, px=256),
    ]
    return out
