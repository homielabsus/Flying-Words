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


BODY = (Path().M(.13, .37)
        .C(.15, .17, .46, .09, .7, .1)
        .C(.9, .13, .975, .27, .97, .38)
        .C(.965, .5, .84, .6, .64, .6)
        .C(.4, .61, .16, .57, .13, .37))


def fish(v, coll):
    ar = .66
    a, b, e, mark = FISH[v]
    fin_col = FIN[v]
    P = Paint(1024, ar, bg=b)
    P.fill(Path().ellipse(.6, .64, .44, .13), a, soft=.08)  # pale belly
    if v == 'clown':
        for band in (Path().ellipse(.37, .34, .058, .31), Path().ellipse(.655, .33, .05, .3, -.08)):
            P.fill(band, mark)
            P.stroke(band, .011, e)
    elif v == 'tang':
        # not a known cartoon fish: soft sky-blue spots instead of a dark patch
        for x, y, r in ((.34, .3, .05), (.5, .22, .04), (.48, .4, .035), (.64, .33, .03)):
            P.fill(Path().ellipse(x, y, r, r), mark)
    else:
        for x in (.42, .6):
            P.fill(Path().ellipse(x, .34, .036, .3, .15), mark, .8)
    P.fill(Path().ellipse(.835, .43, .045, .026), '#ff5f8f', .5)  # cheek
    P.stroke(Path().M(.895, .405).Q(.915, .44, .945, .41), .012, fw.INK, closed=False)  # smile
    body = inflate(f'fish-{v}-body', BODY, toy(f'fish-{v}-skin', b, image=P.image(f'fish-{v}-decal')),
                   ar, layer=0, puff=.72, coll=coll)
    # the stalk that reaches the tail's pivot (box x .1)
    inflate(f'fish-{v}-stalk', Path().ellipse(.15, .37, .12, .075), body.data.materials[0], ar, layer=.01, puff=.5, coll=coll)
    fin = toy(f'fish-{v}-fin', fin_col, rough=.45)
    inflate(f'fish-{v}-dorsal', Path().M(.28, .24).C(.29, .05, .5, -.01, .64, .07).C(.6, .12, .59, .15, .6, .2).Z(),
            fin, ar, layer=.02, puff=.4, coll=coll)
    inflate(f'fish-{v}-belly', Path().M(.36, .5).C(.37, .66, .55, .66, .6, .56).Z(),
            fin, ar, layer=.02, puff=.4, coll=coll)
    # the side fin sits on the body
    pec = Path().M(.6, .44).C(.56, .5, .48, .53, .44, .5).C(.47, .45, .54, .42, .6, .44).Z()
    s = surface(body, .53, .47)
    inflate(f'fish-{v}-pec', pec, fin, ar, layer=s + .006, puff=.3, coll=coll)
    eye(f'fish-{v}-eye', body, .79, .28, .092, coll)


TAILP = (Path().M(.97, .5)
         .C(.62, .3, .36, .1, .12, .16)
         .Q(.3, .5, .12, .84)
         .C(.36, .9, .62, .7, .97, .5))


def tail(v, coll):
    a, b, e = TAIL[v]
    P = Paint(512, 1, bg=b)
    P.fill(Path().M(.5, .5).Q(.25, .15, .0, .05).L(0, .95).Q(.25, .85, .5, .5), a, soft=.12)
    for y in (.3, .5, .7):
        P.stroke(Path().M(.85, .5).L(.3, y), .03, e, .45, closed=False)
    inflate(f'tail-{v}', TAILP, toy(f'fish-{v}-tailskin', b, image=P.image(f'tail-{v}-decal')), 1,
            layer=0, puff=.45, coll=coll)


def sprites():
    """Every sprite of this scene: what to build and how to render it."""
    out = []
    for v in FISH:
        out.append(dict(name=f'fish-{v}', model='FISH', variant=v, file=f'2d/sea/fish-{v}.webp',
                        ar=.66, anchor=[.5, .5], px=512, faces='right', build=lambda c, v=v: fish(v, c),
                        parts=[dict(name=f'fish-{v}-tail', model='FISH_TAIL', file=f'2d/sea/fish-{v}-tail.webp',
                                    ar=1, anchor=[1, .5], size=.32, at=[-.4, -.01], behind=True, fit=False,
                                    build=lambda c, v=v: tail(v, c))]))
    return out
