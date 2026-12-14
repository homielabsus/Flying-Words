"""Under the Sea: the 2D models. Outlines follow FISH / FISH_TAIL in index.html
(line ~5677), made chubbier and softer."""
import fw
from fw import Path, inflate, toy, ball, Paint, circle

SCENE = 'sea'

# light, main, edge, mark  (from the code)
FISH = {
    'clown': ('#ffb36b', '#ff7a1f', '#b84000', '#ffffff'),
    'tang': ('#9fdcff', '#2f6bff', '#173f9e', '#bfe9ff'),
    'yellow': ('#fff3a0', '#ffc21a', '#c98a00', '#ff8fb8'),
    'pink': ('#ffd1ea', '#ff6fb5', '#b8357f', '#ffffff'),
}
FIN = {'clown': '#ff9437', 'tang': '#3fd6d0', 'yellow': '#ffab1a', 'pink': '#ff8cc8'}
TAIL = {
    'clown': ('#ffb36b', '#ff7a1f', '#b84000'),
    'tang': ('#b8fff6', '#3fd6d0', '#178f8a'),
    'yellow': ('#fff3a0', '#ffc21a', '#c98a00'),
    'pink': ('#ffd1ea', '#ff6fb5', '#b8357f'),
}


def surface(obj, x, y):
    """World Y of obj's front surface at sprite point (x, y)."""
    hit, loc, *_ = obj.ray_cast((x, -5.0, -y), (0, 1, 0))
    return loc.y if hit else 0.0


def eye(name, body, x, y, r, coll, look=(0.25, 0.0)):
    """Big friendly eye: a white dome, a dark pupil, a highlight dot."""
    s = surface(body, x, y)
    white = toy('eye-white', '#ffffff', rough=0.3)
    dark = toy('eye-pupil', '#1e1530', rough=0.25, coat=0.6)
    shine = toy('eye-shine', '#ffffff', rough=0.2, emit='#ffffff', emit_strength=2.0)
    ball(name + '-white', (x, s + r * 0.15, -y), (r, r * 0.55, r), white, coll)
    px, py = x + look[0] * r, y + look[1] * r
    pr = r * 0.62
    ball(name + '-pupil', (px, s - r * 0.38, -py), (pr, pr * 0.5, pr), dark, coll)
    ball(name + '-shine', (px + pr * 0.35, s - r * 0.62, -(py - pr * 0.38)), r * 0.2, shine, coll)
    ball(name + '-shine2', (px - pr * 0.35, s - r * 0.6, -(py + pr * 0.4)), r * 0.09, shine, coll)


# The tail's root sits on its pivot: box x .1, y .5 - .01 / .66 (fish() in
# index.html puts the tail at (-.4, -.01) of the fish's size). The body
# narrows to a stalk there that ends in a half circle of radius JOINT_R
# around the pivot, so the tail can swing (±.35 rad) under it.
JOINT = (.1, .32)
JOINT_R = .06
_K = .5523 * JOINT_R  # quarter circle as a cubic
BODY = (Path().M(.1, .26)
        .C(.2, .26, .27, .11, .5, .1)
        .C(.78, .09, .955, .2, .955, .33)
        .C(.955, .47, .8, .57, .52, .57)
        .C(.28, .57, .2, .38, .1, .38)
        .C(.1 - _K, .38, .04, .32 + _K, .04, .32)
        .C(.04, .32 - _K, .1 - _K, .26, .1, .26))


def fish(v, coll):
    ar = .66
    a, b, e, mark = FISH[v]
    fin_col = FIN[v]
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.6, .6, .44, .13), a, soft=.08)  # pale belly
    if v == 'clown':
        for band in (Path().ellipse(.36, .33, .058, .3), Path().ellipse(.65, .33, .05, .3, -.08)):
            P.fill(band, mark)
            P.stroke(band, .011, e)
    elif v == 'tang':
        # not a known cartoon fish: soft sky-blue spots instead of a dark patch
        for x, y, r in ((.34, .3, .05), (.5, .22, .04), (.48, .4, .035), (.64, .33, .03)):
            P.fill(Path().ellipse(x, y, r, r), mark)
    else:
        for x in (.42, .6):
            P.fill(Path().ellipse(x, .34, .036, .3, .15), mark, .8)
    P.fill(Path().ellipse(.82, .4, .04, .024), '#ff5f8f', .5)  # cheek
    P.stroke(Path().M(.87, .37).Q(.89, .405, .92, .375), .012, fw.INK, closed=False)  # smile
    body = inflate(f'fish-{v}-body', BODY, toy(f'fish-{v}-skin', b, image=P.image(f'fish-{v}-decal')),
                   ar, layer=0, puff=.72, coll=coll)
    fin = toy(f'fish-{v}-fin', fin_col, rough=.45)
    inflate(f'fish-{v}-dorsal', Path().M(.3, .2).C(.32, .05, .5, .02, .64, .08).C(.6, .11, .6, .14, .61, .18).Z(),
            fin, ar, layer=.02, puff=.4, coll=coll)
    inflate(f'fish-{v}-belly', Path().M(.36, .52).C(.38, .64, .55, .64, .6, .55).Z(),
            fin, ar, layer=.02, puff=.4, coll=coll)
    # the side fin sits on the body
    pec = Path().M(.6, .4).C(.56, .46, .48, .49, .44, .46).C(.47, .41, .54, .38, .6, .4).Z()
    s = surface(body, .53, .43)
    inflate(f'fish-{v}-pec', pec, fin, ar, layer=s + .006, puff=.3, coll=coll)
    eye(f'fish-{v}-eye', body, .78, .27, .092, coll)


# The tail in its own box (1 x 1, pivot at the right middle). Its root is the
# left half of the body's joint circle (radius JOINT_R / .32 here), hidden
# under the body; the fin comes out of it through a narrow stalk.
_R = JOINT_R / .32
_C45 = _R * .7071
_A = .2652 * _R  # 45 degree arc as a cubic
TAILP = (Path().M(1, .5 - _R)
         .C(1 - _A, .5 - _R, 1 - _C45 + _A * .7071, .5 - _C45 - _A * .7071, 1 - _C45, .5 - _C45)
         .C(.72, .3, .35, .08, .1, .1)
         .Q(.36, .5, .1, .9)
         .C(.35, .92, .72, .7, 1 - _C45, .5 + _C45)
         .C(1 - _C45 + _A * .7071, .5 + _C45 + _A * .7071, 1 - _A, .5 + _R, 1, .5 + _R)
         .Z())


def tail(v, coll):
    a, b, e = TAIL[v]
    P = Paint(512, 1, bg=b)
    P.fill(Path().ellipse(1, .5, .34, .34), FISH[v][1], soft=.16)  # the body's colour at the root
    P.fill(Path().M(.5, .5).Q(.25, .15, .0, .05).L(0, .95).Q(.25, .85, .5, .5), a, soft=.12)
    for y in (.27, .5, .73):
        P.stroke(Path().M(.75, .5).L(.3, y), .03, e, .45, closed=False)
    inflate(f'tail-{v}', TAILP, toy(f'fish-{v}-tailskin', b, image=P.image(f'tail-{v}-decal')), 1,
            layer=0, puff=.45, coll=coll)


def sprites():
    """Every sprite of this scene: what to build and how to render it."""
    out = []
    for v in FISH:
        out.append(dict(name=f'fish-{v}', model='FISH', variant=v, file=f'2d/sea/fish-{v}.webp',
                        ar=.66, anchor=[.5, .5], px=512, faces='right', build=lambda c, v=v: fish(v, c),
                        joint=dict(at=[JOINT[0], JOINT[1] / .66], r=JOINT_R, cone=65),
                        parts=[dict(name=f'fish-{v}-tail', model='FISH_TAIL', file=f'2d/sea/fish-{v}-tail.webp',
                                    ar=1, anchor=[1, .5], size=.32, at=[-.4, -.01], behind=True, fit=False,
                                    build=lambda c, v=v: tail(v, c))]))
    return out
