"""Under the Sea: the 2D models. Outlines follow FISH / FISH_TAIL in index.html
(line ~5677), made chubbier and softer."""
import fw
from fw import Path, inflate, toy, ball, Paint, circle
import math
import bpy
from scenes2d.kit import surface, eye, eyes, face_decal, tube, curve, part, sprite, mix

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



def crab(coll):
    ar = .7
    red, light, dark = '#ff5545', '#ffa08c', '#c92f2f'
    leg = toy('crab-leg', '#f0483e', rough=.45)
    for d in (-1, 1):
        for k in range(3):
            pts = curve((.5 + d * .2, .5 + k * .04), (.5 + d * (.36 + k * .03), .5 + k * .03), (.5 + d * (.41 + k * .035), .655))
            inflate(f'crab-leg{d}{k}', tube(pts, .052, .042), leg, ar, layer=.04, puff=.35, coll=coll)
        arm = curve((.5 + d * .2, .4), (.5 + d * .33, .3), (.5 + d * .35, .21))
        inflate(f'crab-arm{d}', tube(arm, .055, .045), leg, ar, layer=.03, puff=.35, coll=coll)
        claw = toy(f'crab-claw{d}', red, rough=.4)
        part(f'crab-claw{d}', Path().ellipse(.5 + d * .36, .17, .095, .072, d * .45), None, ar, coll, layer=-.01, puff=.55, mat=claw)
        part(f'crab-pinch{d}', Path().ellipse(.5 + d * .41, .085, .05, .03, d * 1.0), None, ar, coll, layer=0, puff=.45, mat=claw)
        stalk = inflate(f'crab-stalk{d}', tube(curve((.5 + d * .075, .32), (.5 + d * .08, .25), (.5 + d * .085, .2)), .032),
                        leg, ar, layer=.02, puff=.3, coll=coll)
        eye(f'crab-eye{d}', stalk, .5 + d * .085, .16, .055, coll, look=(.1 * d, 0))
    P = Paint(1024, ar, bg=red)
    P.fill(Path().ellipse(.5, .36, .2, .09), light, .8, soft=.08)
    face_decal(P, .5, .42, .06)
    part('crab-body', Path().ellipse(.5, .45, .255, .18), None, ar, coll, puff=.62,
         mat=toy('crab-body-m', red, image=P.image('crab-decal')))


def jelly(coll):
    ar = .78
    bell = Path().M(.08, .62).C(.06, .1, .94, .1, .92, .62)
    for k in range(5):
        x0 = .92 - k * .168
        bell.Q(x0 - .084, .74, x0 - .168, .62)
    P = Paint(1024, ar, bg='#ff86cf')
    P.fill(Path().ellipse(.5, .22, .4, .2), '#ffe2f6', .9, soft=.12)
    P.fill(Path().ellipse(.5, .7, .5, .08), '#e05cbc', .6, soft=.06)
    for x, y, r in ((.27, .4, .04), (.73, .38, .035), (.36, .24, .03), (.64, .22, .025)):
        P.fill(Path().ellipse(x, y, r, r), '#ffffff', .75)
    face_decal(P, .5, .46, .085, cheek='#ff4f9a')
    body = part('jelly-bell', bell, None, ar, coll, puff=.6, mat=toy('jelly-m', '#ff86cf', rough=.32, coat=.6, image=P.image('jelly-decal')))
    eyes(body, .5, .45, .085, coll, r=.062)


def starfish(v, coll):
    a, b, e = {'orange': ('#ffc48a', '#ff7a3c', '#c24e14'), 'pink': ('#ffd1ea', '#ff6fb5', '#b8357f')}[v]
    cx, cy, ro, ri = .5, .54, .45, .23
    pts = []
    for i in range(360):
        t = i / 360 * 2 * math.pi
        k = ((1 + math.cos(5 * t)) / 2) ** 1.4
        r = ri + (ro - ri) * k
        pts.append((cx + r * math.sin(t), cy - r * math.cos(t)))
    path = Path()
    path.subs.append(pts)
    P = Paint(1024, 1, bg=b)
    P.fill(Path().ellipse(cx, cy, .2, .2), a, .9, soft=.12)
    for k in range(5):
        t = k / 5 * 2 * math.pi
        for r in (.2, .3, .38):
            P.fill(Path().ellipse(cx + r * math.sin(t), cy - r * math.cos(t), .02, .02), '#ffffff', .7)
    face_decal(P, cx, cy - .03, .07, ink='#5a1a00')
    body = part(f'starfish-{v}', path, None, 1, coll, puff=.5, mat=toy(f'starfish-{v}-m', b, image=P.image(f'starfish-{v}-decal')))
    eyes(body, cx, cy - .04, .07, coll, r=.055)


def shell(coll):
    ar = .85
    hinge = (.5, .76)
    top = curve((.1, .38), (.12, .06), (.88, .06), (.9, .38), n=60)
    n = 6
    for i in range(n):
        p0, p1 = top[i * 10], top[(i + 1) * 10]
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        dx, dy = mx - hinge[0], my - hinge[1]
        L = math.hypot(dx, dy)
        ctrl = (mx + dx / L * .06, my + dy / L * .06)
        w = Path().M(*hinge).L(*p0).Q(*ctrl, *p1).Z()
        part(f'shell-rib{i}', w, '#ffd3e4' if i % 2 else '#ffbcd6', ar, coll, puff=.32, rough=.35)
    part('shell-hinge', Path().M(.4, .8).L(.6, .8).L(.57, .7).L(.43, .7).Z(), '#ffa9c9', ar, coll, layer=-.03, puff=.3)
    ball('shell-pearl', (.5, -.03, -.62), .05, toy('pearl', '#fff6fb', rough=.2, coat=.8), coll)


def coral(v, coll):
    a, b = {'pink': ('#ff9ac8', '#e0479e'), 'orange': ('#ffb36b', '#ff6a3a'), 'purple': ('#c9a2ff', '#8b5cf6')}[v]
    stem = toy(f'coral-{v}-m', mix(a, b, .55), rough=.45)
    tip = toy(f'coral-{v}-tip', a, rough=.35)
    n = [0]

    def branch(x, y, ang, ln, w, d):
        x2, y2 = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        n[0] += 1
        inflate(f'coral-{v}-b{n[0]}', tube([(x, y), ((x + x2) / 2, (y + y2) / 2), (x2, y2)], w * 1.15, w), stem, 1,
                layer=.01 * d, puff=.45, coll=coll)
        if d > 0:
            branch(x2, y2, ang - .45, ln * .72, w * .8, d - 1)
            branch(x2, y2, ang + .4, ln * .7, w * .8, d - 1)
        else:
            part(f'coral-{v}-t{n[0]}', Path().ellipse(x2, y2, w * .8, w * .8), None, 1, coll, layer=-.02, puff=.8, mat=tip)
    branch(.5, 1.0, -math.pi / 2, .29, .1, 3)


def bubble(coll):
    bpy.ops.mesh.primitive_torus_add(major_radius=.4, minor_radius=.045, major_segments=64, minor_segments=16,
                                     location=(.5, 0, -.5), rotation=(math.pi / 2, 0, 0))
    ring = bpy.context.active_object
    for c in list(ring.users_collection):
        c.objects.unlink(ring)
    coll.objects.link(ring)
    ring.data.materials.append(toy('bubble-ring', '#e8fdff', rough=.2, coat=.8, emit='#bff6ff', emit_strength=.4))
    ring.data.shade_smooth()
    shine = toy('bubble-shine', '#ffffff', rough=.2, emit='#ffffff', emit_strength=1.5)
    ball('bubble-shine', (.34, -.1, -.34), (.1, .04, .07), shine, coll)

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
    out.append(sprite(SCENE, 'CRAB', 'crab', .7, crab))
    out.append(sprite(SCENE, 'JELLY', 'jelly', .78, jelly))
    for v in ('pink', 'orange', 'purple'):
        out.append(sprite(SCENE, 'CORAL', f'coral-{v}', 1, lambda c, v=v: coral(v, c), anchor=(.5, 1), variant=v, ground=True))
    for v in ('orange', 'pink'):
        out.append(sprite(SCENE, 'STARFISH', f'starfish-{v}', 1, lambda c, v=v: starfish(v, c), variant=v))
    out.append(sprite(SCENE, 'SHELL', 'shell', .85, shell))
    out.append(sprite(SCENE, 'BUBBLE', 'bubble', 1, bubble, px=128, outline=None, lines=False))
    return out
