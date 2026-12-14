"""Models that several scenes use: cloud, bird (+ wing), tree, moon, dark palm.
Each lives in the scene the brief lists it under; the others reuse the file."""
import math
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, sleepy_decal, blobs, tube, curve, part, on, mix

# cloud tones from the code: top, middle, bottom
CLOUD = {
    'day': ('#ffffff', '#ffffff', '#dbe9fb'),
    'pink': ('#fff7fb', '#ffe3f1', '#f4c4e4'),
    'dusk': ('#ffd3c4', '#ff9fa6', '#b46aa6'),
    'candy': ('#fff0fa', '#ffc9ea', '#c9b6ff'),
    'night': ('#a99ad8', '#8a7cc7', '#5b4d9b'),
}
CLOUD_PUFFS = [(.3, .32, .16), (.52, .25, .19), (.73, .31, .15), (.16, .4, .11), (.86, .4, .1),
               (.4, .42, .14), (.62, .42, .14)]


def cloud(v, coll):
    ar = .62
    tone = v.replace('-face', '')
    top, mid, bot = CLOUD[tone]
    P = Paint(1024, ar, bg=mid)
    P.fill(Path().ellipse(.5, .18, .5, .16), top, soft=.12)
    P.fill(Path().ellipse(.5, .56, .55, .12), bot, soft=.1)
    face = v.endswith('-face')
    sleepy = tone in ('dusk', 'night')
    if face:
        (sleepy_decal if sleepy else face_decal)(P, .5, .38, .065, cheek='#ff7aa8')
    body = part(f'cloud-{v}', blobs(CLOUD_PUFFS, .5, .36), None, ar, coll, puff=.5, rough=.5,
                mat=toy(f'cloud-{v}-m', mid, rough=.5, coat=.15, image=P.image(f'cloud-{v}-decal')))
    if face and not sleepy:
        eyes(body, .5, .37, .065, coll, r=.048)


BIRD = {'blue': ('#8fd3ff', '#3a8dde', '#2a5f9e'), 'red': ('#ffb0a0', '#ff5a4a', '#b8322a')}
BWING = {'blue': ('#cfeeff', '#5aa8ec'), 'red': ('#ffd6cc', '#ff7a6a')}


def bird(v, coll):
    ar = .8
    a, b, e = BIRD[v]
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.45, .32, .22, .12), a, .9, soft=.1)
    P.fill(Path().ellipse(.52, .58, .18, .1), '#ffffff', .85, soft=.04)
    P.fill(Path().ellipse(.67, .49, .04, .024), '#ff6e96', .6)
    body = part(f'bird-{v}', Path().ellipse(.48, .45, .3, .25), None, ar, coll, puff=.7,
                mat=toy(f'bird-{v}-m', b, image=P.image(f'bird-{v}-decal')))
    part(f'bird-{v}-tail', Path().M(.24, .4).Q(.12, .28, .04, .29).Q(.05, .42, .08, .53).Q(.15, .5, .24, .5).Z(),
         b, ar, coll, layer=.03, puff=.35)
    part(f'bird-{v}-beak', Path().M(.75, .4).Q(.86, .41, .93, .46).Q(.86, .5, .75, .52).Z(), '#ffb020', ar, coll,
         layer=on(body, .76, .46) - .02, puff=.35)
    eye(f'bird-{v}-eye', body, .66, .35, .062, coll, look=(.3, 0))


def bird_wing(v, coll):
    a, b = BWING[v]
    P = Paint(512, .6, bg=b)
    P.fill(Path().ellipse(.6, .1, .5, .16), a, soft=.12)
    part(f'bwing-{v}', Path().M(.1, .5).C(.2, .05, .7, .02, .95, .1).C(.7, .3, .55, .5, .1, .5).Z(), None, .6, coll,
         puff=.35, mat=toy(f'bwing-{v}-m', b, image=P.image(f'bwing-{v}-decal')))


def bird_parts(scene, v):
    """The wing part as the code places it (bird() in index.html)."""
    return [dict(name=f'bwing-{v}', model='BIRD_WING', file=f'2d/{scene}/bwing-{v}.webp', ar=.6, anchor=[.15, .85],
                 size=.6, at=[-.02, -.02], behind=True, rot=-.15, moves='flaps by sy', fit=False,
                 build=lambda c, v=v: bird_wing(v, c))]


TREE = {'green': ('#9be86a', '#3fae3a'), 'deep': ('#7fd36a', '#2f9447')}


def tree(v, coll):
    ar = 1.25
    a, b = TREE[v]
    part(f'tree-{v}-trunk', Path().M(.44, 1.3).L(.465, .74).Q(.5, .7, .535, .74).L(.56, 1.3).Z(), '#8a5a3c', ar, coll,
         layer=.05, puff=.4)
    crown = [(.5, .42, .3), (.3, .62, .22), (.7, .62, .22), (.5, .7, .22)]
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.42, .36, .26, .22), a, soft=.16)
    P.fill(Path().ellipse(.5, .86, .38, .1), mix(b, '#0b3d12', .35), .7, soft=.08)
    body = part(f'tree-{v}', blobs(crown, .5, .56), None, ar, coll, puff=.5,
                mat=toy(f'tree-{v}-m', b, rough=.48, image=P.image(f'tree-{v}-decal')))
    if v == 'green':
        apple = toy('apple', '#ff4d6d', rough=.3, coat=.6)
        for x, y in ((.36, .5), (.62, .42), (.7, .66), (.45, .7)):
            ball(f'tree-apple-{x}', (x, on(body, x, y) - .01, -y), .042, apple, coll)


def moon(coll):
    P = Paint(1024, 1, bg='#fff0b3')
    P.fill(Path().ellipse(.4, .38, .3, .3), '#fffbe8', soft=.2)
    P.fill(Path().ellipse(.6, .64, .36, .3), '#ffd86b', .7, soft=.2)
    for x, y, r in ((.3, .36, .07), (.68, .3, .05), (.7, .64, .08), (.3, .7, .05)):
        P.fill(Path().ellipse(x, y, r, r), '#f0c75e', .55, soft=.02)
    sleepy_decal(P, .5, .52, .09, ink='#8a5a10', cheek='#ff8c8c')
    part('moon', Path().ellipse(.5, .5, .44, .44), None, 1, coll, puff=.55,
         mat=toy('moon-m', '#fff0b3', rough=.45, image=P.image('moon-decal')))


def palm_dark(coll):
    """Sunset palm: a soft dark-plum silhouette (it stands against the sun)."""
    ar = 1.3
    P = Paint(512, ar, bg='#3a1852')
    P.fill(Path().ellipse(.58, .2, .5, .2), '#6a3488', soft=.14)
    dark = toy('palm-dark-m', '#3a1852', rough=.5, coat=.1, image=P.image('palm-dark-decal'))
    trunk = curve((.52, 1.32), (.5, .9), (.45, .62), (.57, .35), n=40)
    inflate('palm-dark-trunk', tube(trunk, .085, .06), dark, ar, layer=.03, puff=.35, coll=coll)
    for i, (ang, ln) in enumerate([(-2.7, .44), (-2.2, .4), (-1.5, .3), (-.9, .42), (-.4, .44), (.2, .36), (2.9, .38)]):
        frond(f'palm-dark-f{i}', (.58, .34), ang, ln, dark, ar, coll)
    ball('palm-dark-nut', (.58, -.02, -.36), .045, dark, coll)


def frond(name, root, ang, ln, mat, ar, coll, layer=0.0):
    """A palm frond: a leaf that arches out and droops, with a notched edge."""
    ca, sa = math.cos(ang), math.sin(ang)

    def T(x, y):
        return root[0] + x * ca - y * sa, root[1] + x * sa + y * ca
    pts = []
    for i in range(41):  # upper edge, a little sag
        t = i / 40
        w = .085 * math.sin(math.pi * t) ** .8 * (1 + .25 * math.sin(t * 6 * math.pi) ** 2)
        pts.append(T(ln * t, -w + .05 * t * t))
    for i in range(40, -1, -1):
        t = i / 40
        w = .03 * math.sin(math.pi * t) ** .8
        pts.append(T(ln * t, w + .05 * t * t))
    p = Path()
    p.subs.append(pts)
    return inflate(name, p, mat, ar, layer=layer, puff=.3, coll=coll)
