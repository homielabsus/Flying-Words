"""Dino Valley 3D: the T. rex, long-neck, triceratops, pterodactyl and the egg
with its hatchling (def3D('dino3d'), index.html ~7510).

Same parts, sizes, colours and pivots as the code (necks and tails are
joint chains, as K.chain). Clips loop in place; the page keeps the walking
circles. The volcano, palms, ferns, rocks and pond are scenery."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, spike, pole, flat, dome, eyes, chain

TAU = 2 * math.pi


def ease(x):
    return x * x * (3 - 2 * x)


def rex(coll):
    G = mat('rex-green', '#5fbf4a', rough=.42)
    G2 = mat('rex-dark', '#3f9a3a', rough=.42)
    cream = mat('rex-belly', '#ffe9a8', rough=.45)
    pink = mat('mouth', '#ff7a8a', rough=.4)
    tooth = mat('tooth', '#ffffff', rough=.3)
    ink = mat('ink', '#1b1b3a', rough=.3)
    root = node('rex', coll=coll)
    rb = node('body', 0, 3.15, 0, root, coll, rot=(-.22, 0, 0))
    blob('torso', G, 1.25, 1.35, 2.1, 0, 0, 0, rb, coll, seg=24)
    blob('belly', cream, 1.02, 1.05, 1.75, 0, -.34, .3, rb, coll)
    for k in range(4):
        blob(f'plate-{k}', G2, .46 - .05 * k, .18, .36, 0, 1.3 - .06 * k, .7 - .75 * k, rb, coll, seg=12)
    neck = node('neck', 0, .95, 1.55, rb, coll)
    blob('neck-ball', G, .82, 1, .9, 0, .25, .15, neck, coll)
    head = node('head', 0, .95, .55, neck, coll, rot=(.22, 0, 0))
    block('skull', G, 1.45, 1.05, 2, 0, .3, .85, head, coll, bevel=.4)
    block('brow', G2, 1.5, .3, .9, 0, .86, .25, head, coll, bevel=.12)
    jaw = node('jaw', 0, -.22, .05, head, coll)
    block('jaw-box', G2, 1.25, .34, 1.75, 0, -.17, .85, jaw, coll, bevel=.14)
    block('tongue', pink, 1, .06, 1.4, 0, .01, .85, jaw, coll, bevel=.03)
    for s in (-1, 1):
        for i in range(5):
            spike(f'tooth-{s:+d}-{i}', tooth, .09, .26, s * .6, -.3, .35 + .34 * i, head, coll, rot=(math.pi, 0, 0), seg=6)
            if i < 4:
                spike(f'jaw-tooth-{s:+d}-{i}', tooth, .08, .2, s * .52, .1, .5 + .34 * i, jaw, coll, seg=6)
        blob(f'nostril-{s:+d}', ink, .07, .07, .07, s * .32, .55, 1.86, head, coll, seg=8)
    eyes('', .25, .56, 0, .98, .55, head, coll)
    for s, side in ((-1, 'L'), (1, 'R')):
        a = node(f'arm-{side}', s * 1.05, -.25, 1.2, rb, coll)
        blob(f'upper-{side}', G2, .17, .5, .17, 0, -.35, .12, a, coll, seg=12)
        blob(f'fore-{side}', G2, .14, .14, .3, 0, -.75, .35, a, coll, seg=12)
        leg = node(f'leg-{side}', s * .92, 2.75, -.15, root, coll)
        blob(f'thigh-{side}', G2, .62, 1.15, .85, 0, -.75, 0, leg, coll)
        blob(f'shin-{side}', G2, .33, .9, .36, 0, -1.9, .12, leg, coll, seg=14)
        block(f'foot-{side}', G2, .78, .3, 1.3, 0, -2.6, .45, leg, coll, bevel=.13)
        for tx in (-.26, 0, .26):
            spike(f'toe-{side}-{tx}', tooth, .09, .3, tx, -2.62, 1.15, leg, coll, rot=(math.pi / 2, 0, 0), seg=6)
    js = chain('tail-', rb, 6, 0, .04, -.95, coll, 0, .05, -1.75)
    for k, j in enumerate(js):
        r = 1 - .15 * k
        blob(f'tail-ball-{k}', G2 if k % 2 else G, r, r, .8, 0, 0, 0, j, coll, seg=16)
    return root


def rex_walk(root, seconds):
    """The code's stomp (1.9 s loop): two steps, a bob, a swishing tail."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, 3.15 + .14 * abs(math.sin(u)), 0)
        O['body'].rotation_quaternion = Q(-.22, 0, .04 * math.sin(u))
        O['leg-L'].rotation_quaternion = Q(.6 * math.sin(u), 0, 0)
        O['leg-R'].rotation_quaternion = Q(.6 * math.sin(u + math.pi), 0, 0)
        for k in range(6):
            O[f'tail-{k}'].rotation_quaternion = Q(0, .16 * math.sin(u - .7 * k), 0)
        O['jaw'].rotation_quaternion = Q(.1 + .08 * math.sin(u), 0, 0)
        O['head'].rotation_quaternion = Q(.22, .25 * math.sin(u), 0)
        for i, side in enumerate(('L', 'R')):
            O[f'arm-{side}'].rotation_quaternion = Q(.3 * math.sin(2 * u + 2 * i), 0, 0)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('walk', root, seconds, pose)


def rex_roar(root, seconds):
    """Head up, jaw wide open, little arms up (2.4 s loop)."""
    def pose(O, t):
        q = t / seconds
        r = math.sin(math.pi * min(1, max(0, (q - .1) / .7))) ** .7
        O['jaw'].rotation_quaternion = Q(.1 + .55 * r + .04 * r * math.sin(TAU * 8 * q), 0, 0)
        O['head'].rotation_quaternion = Q(.22 - .35 * r, 0, 0)
        O['neck'].rotation_quaternion = Q(-.15 * r, 0, 0)
        for i, side in enumerate(('L', 'R')):
            O[f'arm-{side}'].rotation_quaternion = Q(-.8 * r, 0, 0)
        for k in range(6):
            O[f'tail-{k}'].rotation_quaternion = Q(-.05 * r, .06 * math.sin(TAU * q - .7 * k), 0)
    K.clip('roar', root, seconds, pose)


def longneck(coll):
    P1 = mat('neck-blue', '#7a8cf0', rough=.42)
    P2 = mat('neck-dark', '#5a6ad8', rough=.42)
    pale = mat('neck-pale', '#dfe6ff', rough=.45)
    leaf = mat('leaf', '#3fae4a', rough=.45)
    ink = mat('ink', '#1b1b3a', rough=.3)
    root = node('longneck', coll=coll)
    blob('torso', P1, 2.1, 1.9, 3.2, 0, 3.6, 0, root, coll, seg=24)
    blob('belly', pale, 1.8, 1.4, 2.8, 0, 3.1, .1, root, coll)
    for i, (x, z) in enumerate(((-1.25, 1.7), (1.25, 1.7), (-1.25, -1.7), (1.25, -1.7))):
        pole(f'leg-{i}', P2, .56, 2.6, x, 1.3, z, root, coll, seg=14)
        pole(f'foot-{i}', pale, .6, .3, x, .15, z, root, coll, seg=14)
    js = chain('neck-', root, 8, 0, .98, .42, coll, 0, 4.4, 2.6)
    for k, j in enumerate(js):
        j.rotation_quaternion = Q((.25 if k == 0 else .1) + .065, 0, 0)  # the code's resting curve
        r = .82 - .05 * k
        blob(f'neck-ball-{k}', P1 if k % 2 else P2, r, .7, r, 0, 0, 0, j, coll, seg=16)
    head = node('head', 0, .7, .5, js[-1], coll, rot=(-.95, 0, 0))
    blob('skull', P1, .62, .52, .9, 0, 0, .2, head, coll)
    blob('snout', pale, .5, .3, .6, 0, -.2, .45, head, coll)
    eyes('', .2, .46, 0, .28, .4, head, coll)
    for s in (-1, 1):
        blob(f'nostril-{s:+d}', ink, .05, .05, .05, s * .2, .12, 1.06, head, coll, seg=8)
    lf = node('leaf-pivot', 0, -.3, 1, head, coll)
    blob('leaf-blade', leaf, .5, .08, .3, 0, 0, 0, lf, coll, seg=12)
    tj = chain('tail-', root, 7, 0, -.34, -.95, coll, 0, 3.7, -2.9)
    for k, j in enumerate(tj):
        r = 1.05 - .14 * k
        blob(f'tail-ball-{k}', P2 if k % 2 else P1, r, r, .85, 0, 0, 0, j, coll, seg=14)
    return root


def munch(root, seconds):
    """The code's slow neck dip and munching, as a 6 s loop."""
    def pose(O, t):
        u = TAU * t / seconds
        dip = .5 + .5 * math.sin(u)
        for k in range(8):
            O[f'neck-{k}'].rotation_quaternion = Q((.25 if k == 0 else .1) + .13 * dip + .02 * math.sin(2 * u + k),
                                                   0, .03 * math.sin(u + .5 * k))
        O['head'].rotation_quaternion = Q(-.9 - .1 * dip + .08 * math.sin(7 * u), 0, 0)
        O['leaf-pivot'].rotation_quaternion = Q(0, 0, .3 * math.sin(7 * u))
        for k in range(7):
            O[f'tail-{k}'].rotation_quaternion = Q(0, .12 * math.sin(2 * u - .6 * k), 0)
        b = K.blink(t, seconds, at=.3)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('munch', root, seconds, pose)


def tricera(coll):
    O1 = mat('tri-orange', '#ff9a4a', rough=.42)
    O2 = mat('tri-dark', '#e8742a', rough=.42)
    horn = mat('horn', '#fff3d6', rough=.4)
    cream = mat('tri-belly', '#ffe9a8', rough=.45)
    root = node('tricera', coll=coll)
    tb = node('body', 0, 1.75, 0, root, coll)
    blob('torso', O1, 1.25, 1.15, 2, 0, 0, 0, tb, coll, seg=24)
    blob('belly', cream, 1.05, .8, 1.7, 0, -.4, .1, tb, coll)
    head = node('head', 0, .15, 1.9, tb, coll)
    blob('skull', O1, .9, .82, 1.05, 0, 0, .35, head, coll)
    block('beak', horn, .5, .42, .5, 0, -.25, 1.3, head, coll, bevel=.14)
    pole('frill', O2, 1.5, .16, 0, .7, -.35, head, coll, rot=(math.pi / 2 - .5, 0, 0), seg=24)
    for k in range(7):
        a = -1.25 + k * 2.5 / 6
        spike(f'frill-spike-{k}', horn, .14, .36, 1.5 * math.sin(a), .72 + 1.3 * math.cos(a), -.95 + .7 * math.cos(a),
              head, coll, rot=(0, 0, -a), seg=6)
    for s in (-1, 1):
        spike(f'brow-horn-{s:+d}', horn, .17, 1.3, s * .42, .75, .95, head, coll, rot=(.95, 0, 0), seg=10)
    spike('nose-horn', horn, .14, .5, 0, .3, 1.35, head, coll, rot=(.7, 0, 0), seg=8)
    eyes('', .19, .62, 0, .22, .78, head, coll, turn=.5)
    for i, (x, z) in enumerate(((-.75, 1.1), (.75, 1.1), (-.75, -1.1), (.75, -1.1))):
        leg = node(f'leg-{i}', x, 1.35, z, root, coll)
        pole(f'leg-pole-{i}', O2, .36, 1.25, 0, -.6, 0, leg, coll, seg=14)
        pole(f'hoof-{i}', horn, .38, .2, 0, -1.25, 0, leg, coll, seg=14)
    js = chain('tail-', tb, 4, 0, -.08, -.6, coll, 0, -.1, -1.8)
    for k, j in enumerate(js):
        blob(f'tail-ball-{k}', O2, .6 - .13 * k, .55 - .12 * k, .55, 0, 0, 0, j, coll, seg=14)
    return root


def tri_walk(root, seconds):
    """The code's trot (1.75 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, 1.75 + .06 * abs(math.sin(u)), 0)
        O['head'].rotation_quaternion = Q(.08 * math.sin(u), .2 * math.sin(u), 0)
        for i, ph in enumerate((0, math.pi, math.pi, 0)):
            O[f'leg-{i}'].rotation_quaternion = Q(.45 * math.sin(u + ph), 0, 0)
        for k in range(4):
            O[f'tail-{k}'].rotation_quaternion = Q(0, .2 * math.sin(u - .8 * k), 0)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('walk', root, seconds, pose)


PT_WING = [(0, 1.1), (5.2, .4), (4.2, -.4), (3, -.5), (2.4, -1.3), (1.2, -1), (0, -1.5)]


def ptero(coll):
    Q1 = mat('ptero-red', '#d9534f', rough=.42)
    Q2 = mat('ptero-wing', '#ffb36b', rough=.45)
    horn = mat('horn', '#fff3d6', rough=.4)
    root = node('ptero', coll=coll)
    pb = node('body', parent=root, coll=coll)
    blob('torso', Q1, .5, .45, 1.5, 0, 0, 0, pb, coll)
    head = node('head', 0, .25, 1.5, pb, coll)
    blob('skull', Q1, .42, .4, .55, 0, 0, 0, head, coll, seg=16)
    spike('beak', horn, .18, 1.5, 0, -.05, 1.05, head, coll, rot=(math.pi / 2, 0, 0), seg=10)
    spike('crest', Q1, .16, 1.2, 0, .3, -.7, head, coll, rot=(-math.pi / 2 + .3, 0, 0), seg=8)
    eyes('', .13, .34, 0, .12, .28, head, coll, turn=.6)
    for s, side in ((-1, 'L'), (1, 'R')):
        w = node(f'wing-{side}', s * .35, .1, 0, pb, coll)
        flat(f'wing-{side}-skin', Q2, PT_WING, 0, 0, 0, w, coll, sx=s, thick=.07)
        blob(f'foot-{side}', Q1, .1, .1, .25, s * .2, -.35, -1.2, pb, coll, seg=8)
    return root


def flap(root, seconds):
    """Wings beat twice a loop (1.4 s), the body rises and dips with them."""
    def pose(O, t):
        u = TAU * t / seconds
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'wing-{side}'].rotation_quaternion = Q(0, 0, -s * (.25 + .6 * math.sin(u)))
        O['body'].location = P(0, -.25 * math.sin(u + .6), 0)
        O['head'].rotation_quaternion = Q(.1 * math.sin(u + 1.2), 0, 0)
    K.clip('flap', root, seconds, pose)


def egg(coll):
    shell = mat('egg-shell', '#fff3d6', rough=.4)
    spot = mat('egg-spot', '#9fd0ff', rough=.4)
    baby_m = mat('baby', '#9be86a', rough=.42)
    root = node('egg', coll=coll)
    rock = node('shell', parent=root, coll=coll)
    dome('shell-bowl', shell, 1.1, 0, 1.2, 0, rock, coll, rot=(math.pi, 0, 0), frac=.55, scale=(1, 1.2, 1), seg=24)
    for k in range(5):
        a = 1.3 * k
        blob(f'spot-{k}', spot, .2, .2, .05, .99 * math.cos(a), .7 + .25 * (k % 2) - .05, .99 * math.sin(a), rock, coll,
             rot=(0, -a + math.pi / 2, 0), seg=10)
    baby = node('baby', 0, .9, 0, root, coll)
    blob('baby-body', baby_m, .62, .6, .66, 0, 0, 0, baby, coll)
    blob('baby-snout', baby_m, .4, .3, .4, 0, -.12, .45, baby, coll, seg=14)
    eyes('', .2, .3, 0, .18, .42, baby, coll, turn=.3)
    dome('baby-cap', shell, .7, 0, .25, -.05, baby, coll, rot=(-.35, 0, 0), frac=.38, seg=20)
    return root


def hatch(root, seconds):
    """The hatchling pops up, looks around and ducks back in (5.6 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        up = ease(min(1, max(0, math.sin(u) * 1.6 + .5)))
        O['baby'].location = P(0, .75 + .95 * up, 0)
        O['baby'].rotation_quaternion = Q(0, .5 * math.sin(2 * u), 0)
        O['shell'].rotation_quaternion = Q(0, 0, .07 * math.sin(10 * u) * (1 - up))
        b = K.blink(t, seconds, at=.2)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('hatch', root, seconds, pose)


def characters():
    return [
        dict(name='rex', build=rex, clips=[('walk', rex_walk, 1.9), ('roar', rex_roar, 2.4)], origin='feet',
             preview=dict(clip='roar', frame=30, cam=((9, -8, 4), (0, -.5, 3.1)), ortho=8.4, w=800, h=900)),
        dict(name='longneck', build=longneck, clips=[('munch', munch, 6.0)], origin='feet',
             preview=dict(clip='munch', frame=40, cam=((14, -5, 6), (0, -1.5, 5)), ortho=17, w=900, h=900)),
        dict(name='tricera', build=tricera, clips=[('walk', tri_walk, 1.75)], origin='feet',
             preview=dict(clip='walk', frame=8, cam=((7, -8, 3.4), (0, -.6, 1.6)), ortho=6, w=800, h=700)),
        dict(name='ptero', build=ptero, clips=[('flap', flap, 1.4)], origin='center',
             preview=dict(clip='flap', frame=8, cam=((2, -10, 5), (0, 0, 0)), ortho=12, w=1000, h=600)),
        dict(name='egg', build=egg, clips=[('hatch', hatch, 5.6)], origin='ground',
             preview=dict(clip='hatch', frame=30, cam=((3, -8, 3.4), (0, 0, 1.3)), ortho=3.6, w=700, h=800)),
    ]



def poster(roots):
    spots = {'longneck': ((-7.5, 7, 0), .5, 'munch', 40), 'rex': ((-.6, 1, 0), -.35, 'roar', 30),
             'tricera': ((4.6, -1.2, 0), -.7, 'walk', 8), 'egg': ((2.2, -4.2, 0), -.3, 'hatch', 30),
             'ptero': ((5, 6, 9), -.5, 'flap', 8)}
    for name, (loc, rz, clipname, fr) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, fr)
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    return dict(cam=(0, -24, 6.5), target=(0, 0, 4), lens=36, frame=30, light=9.0,
                bg=[(0, '#2aa6c9'), (.5, '#8fdcc8'), (.66, '#ffe9b0'), (.68, '#9fd07a'), (1, '#6dbb4e')],
                rim=('#fff3d6', '#ffe9b0'))
