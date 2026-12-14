"""Cinema: popcorn, clapper board (+ arm) (POPCORN, CLAP, CLAP_ARM)."""
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eyes, face_decal, blobs, part, sprite, on
from scenes2d.snow import star_path

SCENE = 'cinema'


def poly(pts):
    p = Path()
    p.subs.append(list(pts))
    return p


def popcorn(coll):
    ar = 1.2
    pops = [(.3, .36, .12), (.44, .26, .13), (.6, .28, .13), (.72, .38, .11), (.5, .4, .14), (.36, .22, .09), (.64, .18, .09),
            (.5, .14, .1), (.22, .44, .08), (.8, .46, .07)]
    C = Paint(512, ar, bg='#ffefb8')
    for x, y, r in pops:
        C.fill(Path().ellipse(x - r * .25, y - r * .3, r * .55, r * .45), '#fffdf0', soft=.06)
        C.fill(Path().ellipse(x + r * .3, y + r * .4, r * .3, r * .2), '#ffd77a', .7, soft=.04)
    corn = toy('popcorn-m', '#ffefb8', rough=.6, image=C.image('popcorn-d'))
    for i, (x, y, r) in enumerate(pops):  # each kernel puffs on its own
        bump = [(x + r * .55 * dx, y + r * .55 * dy, r * .6) for dx, dy in ((-1, 0), (1, 0), (0, -1), (.7, .7), (-.7, .7))]
        inflate(f'popcorn-k{i}', blobs(bump + [(x, y, r * .8)], x, y, n=200), corn, ar, layer=.04 - .004 * i, puff=.5,
                coll=coll)
    T = Paint(1024, ar, bg='#ffffff')
    for k in range(5):
        x0 = .18 + k * .16 + .04
        T.fill(poly([(x0, .4), (x0 + .07, .4), (.28 + (x0 + .07 - .18) * .71, 1.2), (.28 + (x0 - .18) * .71, 1.2)]), '#ff3b5c')
    T.fill(Path().ellipse(.5, .78, .2, .17), '#ffffff')
    T.fill(Path().ellipse(.5, .84, .045, .04), '#5a1a2a')
    T.fill(Path().ellipse(.5, .86, .03, .02), '#ff7aa0')
    for d in (-1, 1):
        T.fill(Path().ellipse(.5 + d * .1, .8, .03, .018), '#ffa8c8', .8)
    T.fill(Path().ellipse(.5, .45, .3, .03), '#d9dde8', .8, soft=.03)
    tub = part('popcorn', poly([(.18, .42), (.82, .42), (.72, 1.16), (.28, 1.16)]), None, ar, coll, puff=.4,
               mat=toy('tub-m', '#ffffff', rough=.4, image=T.image('tub-d')))
    eyes(tub, .5, .74, .07, coll, r=.045)


def clap(coll):
    ar = .72
    B = Paint(1024, ar, bg='#2e2a4a')
    B.fill(Path().ellipse(.4, .3, .4, .1), '#3b3558', soft=.12)
    for k in range(9):  # the striped band along the top of the board
        x0 = .05 + k * .1
        B.fill(poly([(x0, .08), (x0 + .05, .08), (x0 + .09, .2), (x0 + .04, .2)]), '#ffffff')
    for y in (.32, .46, .58):
        B.stroke(Path().M(.12, y).L(.88, y), .008, '#ffffff', .7, closed=False)
    B.stroke(Path().M(.5, .32).L(.5, .58), .008, '#ffffff', .7, closed=False)
    B.fill(star_path(.28, .6, .05, .022), '#ffd23f')
    B.fill(star_path(.7, .44, .045, .02), '#ffffff')
    part('clap', Path().M(.05, .08).L(.95, .08).L(.95, .66).Q(.95, .68, .93, .68).L(.07, .68).Q(.05, .68, .05, .66).Z(), None,
         ar, coll, puff=.25, flat=.02, mat=toy('clap-m', '#2e2a4a', rough=.35, coat=.5, image=B.image('clap-d')))


def clap_arm(coll):
    ar = .16
    P = Paint(1024, ar, bg='#2e2a4a')
    for k in range(10):
        x0 = .02 + k * .1
        P.fill(poly([(x0, .02), (x0 + .05, .02), (x0 + .07, .14), (x0 + .02, .14)]), '#ffffff')
    part('clap-arm', Path().M(.02, .02).L(.98, .02).L(.98, .14).L(.02, .14).Z(), None, ar, coll, puff=.25, flat=.01,
         mat=toy('clap-arm-m', '#2e2a4a', rough=.35, coat=.5, image=P.image('clap-arm-d')))
    ball('clap-hinge', (.04, -.02, -.08), .035, toy('hinge', '#c9c9d9', rough=.3, metal=.6), coll)


def clap_parts():
    return [dict(name='clap-arm', model='CLAP_ARM', file='2d/cinema/clap-arm.webp', ar=.16, anchor=[.03, .5], size=1,
                 at=[-.45, -.62], behind=False, moves='opens by rot (0 to -.55)', fit=False, build=clap_arm)]


def sprites():
    return [sprite(SCENE, 'POPCORN', 'popcorn', 1.2, popcorn, anchor=(.5, .97), px=1024, ground=True),
            sprite(SCENE, 'CLAP', 'clap', .72, clap, anchor=(.5, .97), px=1024, ground=True, parts=clap_parts())]
