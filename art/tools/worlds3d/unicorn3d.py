"""Unicorn Meadow 3D: the unicorn, the pegasus and the bunny
(def3D('unicorn3d'), index.html ~7946).

Same parts, sizes, colours and pivots as the code. The herd's mane and tail
colours are variants: var-pink, var-blue and var-sun each have a -2 partner
(var-pink-2 ...) for the alternate mane beads, and the GLB is built in pink.
The pegasus has its own fixed colours and wings. The bunny's fur is var-white,
var-tan or var-grey. The castle, rainbow and lollipops are scenery."""
import math
import fw
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, spike, pole, flat, eyes, chain

TAU = 2 * math.pi
HERD = {'pink': ('#ff7ac6', '#b47bff'), 'blue': ('#5fd0ff', '#7dff9a'), 'sun': ('#ffd23f', '#ff7a5a')}
WING = [(0, .6), (1.6, 1.1), (3.8, .5), (3.1, 0), (3, -.7), (2.2, -.9), (2, -1.5), (1, -1.3), (0, -1.3)]


def horse(name, coll, m1, m2, wings=False):
    W = mat('horse-white', '#ffffff', rough=.4)
    horn = mat('horn', '#ffd23f', rough=.3, metal=.2)
    hoof = mat('hoof', '#ffb3d9', rough=.4)
    nose = mat('horse-nose', '#ffd9ec', rough=.45)
    root = node(name, coll=coll)
    b = node('body', 0, 2.05, 0, root, coll)
    blob('torso', W, .78, .82, 1.45, 0, 0, 0, b, coll, seg=24)
    for s in (-1, 1):
        blob(f'spot-{s:+d}', m1, .16, .16, .05, s * .74, .15, -.5, b, coll, rot=(0, s * math.pi / 2, 0), seg=10)
    neck = node('neck', 0, .45, 1.05, b, coll, rot=(.55, 0, 0))
    blob('neck-ball', W, .42, .95, .48, 0, .6, 0, neck, coll, seg=20)
    for k in range(6):
        r = .3 - .016 * k
        blob(f'mane-{k}', m1 if k % 2 == 0 else m2, r, r, r, 0, .15 + .3 * k, -.42, neck, coll, seg=12)
    head = node('head', 0, 1.5, .05, neck, coll, rot=(-.15, 0, 0))
    blob('skull', W, .44, .46, .62, 0, 0, .25, head, coll, seg=20)
    blob('muzzle', nose, .33, .3, .36, 0, -.1, .74, head, coll, seg=16)
    for s in (-1, 1):
        blob(f'nostril-{s:+d}', mat('ink', '#1b1b3a', rough=.3), .05, .05, .03, s * .13, -.05, 1.08, head, coll, seg=8)
        spike(f'ear-{s:+d}', W, .12, .34, s * .26, .5, -.05, head, coll, seg=10)
    spike('horn', horn, .12, 1, 0, .85, .32, head, coll, rot=(.35, 0, 0), seg=12)
    blob('forelock', m2, .2, .16, .2, 0, .48, .2, head, coll, seg=12)
    eyes('', .13, .37, 0, .12, .42, head, coll, turn=.35)
    for i, (sx, sz) in enumerate((sx, sz) for sz in (1, -1) for sx in (-1, 1)):
        g = node(f'leg-{i}', sx * .42, -.35, sz * .9, b, coll)
        pole(f'leg-{i}-pole', W, .17, 1.3, 0, -.65, 0, g, coll, seg=12)
        blob(f'hoof-{i}', hoof, .21, .18, .25, 0, -1.4, .03, g, coll, seg=12)
    for k, j in enumerate(chain('tail-', b, 5, 0, -.3, -.36, coll, 0, .3, -1.35)):
        r = .28 - .03 * k
        blob(f'tail-{k}-ball', m1 if k % 2 == 0 else m2, r, r, r, 0, 0, 0, j, coll, seg=12)
    if wings:
        wm = mat('wing', '#fff0fb', rough=.45)
        for s, side in ((-1, 'L'), (1, 'R')):
            w = node(f'wing-{side}', s * .55, .6, .25, b, coll)
            flat(f'wing-{side}-skin', wm, WING, 0, 0, 0, w, coll, sx=s, s=1.05, thick=.1)
            for k, (u, v) in enumerate(((.8, .9), (1.9, 1.08), (3.0, .82))):  # rounded leading edge
                blob(f'wing-{side}-edge-{k}', m1, .72, .14, .3, s * u, 0, v, w, coll, seg=12)
            for k, (u, v) in enumerate(((.9, -1.5), (2.0, -1.62), (3.1, -.85))):  # feather tips past the trailing edge
                blob(f'wing-{side}-feather-{k}', wm, .5, .11, .36, s * u, 0, v, w, coll, seg=12)
    return root


def unicorn(coll):
    for v, (c1, c2) in HERD.items():
        mat(f'var-{v}', c1, rough=.4)
        mat(f'var-{v}-2', c2, rough=.4)
    root = horse('unicorn', coll, mat('var-pink', ''), mat('var-pink-2', ''))
    fw.swatches([f'var-{v}{e}' for v in HERD for e in ('', '-2')], root, coll)
    return root


def pegasus(coll):
    return horse('pegasus', coll, mat('pega-pink', '#ff7ac6', rough=.4), mat('pega-blue', '#5fd0ff', rough=.4), wings=True)


def _stride(O, u, air=False):
    """The code's gallop: legs swing in pairs, the neck nods, the tail streams."""
    for i in range(4):
        ph = (0, math.pi, math.pi * .5, math.pi * 1.5)[i]
        a = .25 if air else .8
        O[f'leg-{i}'].rotation_quaternion = Q(a * math.sin(2 * u + ph) + (-.5 if air and i < 2 else .5 if air else 0), 0, 0)
    O['neck'].rotation_quaternion = Q(.55 + .12 * math.sin(2 * u), 0, 0)
    for k in range(5):
        O[f'tail-{k}'].rotation_quaternion = Q(.35 + .2 * math.sin(2 * u - .8 * k) if k == 0 else .2 * math.sin(2 * u - .8 * k),
                                               .12 * math.sin(u - .6 * k), 0)


def gallop(root, seconds):
    """Gallops on the spot, bouncing (1.5 s loop: two strides)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, 2.05 + .22 * abs(math.sin(u)), 0)
        O['body'].rotation_quaternion = Q(.06 * math.sin(2 * u), 0, 0)
        _stride(O, u)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('gallop', root, seconds, pose)


def fly(root, seconds):
    """Flies with legs tucked, wings beating twice a loop (1.5 s)."""
    def pose(O, t):
        u = TAU * t / seconds
        f = math.sin(2 * u)
        O['body'].location = P(0, 2.05 - .3 * math.sin(2 * u + .8), 0)
        O['body'].rotation_quaternion = Q(-.08, 0, 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'wing-{side}'].rotation_quaternion = Q(0, 0, s * (.35 + .65 * f))
        _stride(O, u, air=True)
        b = K.blink(t, seconds, .3)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('fly', root, seconds, pose)


BUNNY = {'white': '#ffffff', 'tan': '#e8cfa8', 'grey': '#cfd3e6'}


def bunny(coll):
    for v, c in BUNNY.items():
        mat(f'var-{v}', c, rough=.55)
    fur = mat('var-white', '')
    pink = mat('bunny-ear', '#ffc2d8', rough=.5)
    root = node('bunny', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', fur, .42, .4, .58, 0, .45, 0, b, coll, seg=20)
    blob('tail', mat('bunny-tail', '#ffffff', rough=.6), .18, .18, .18, 0, .55, -.58, b, coll, seg=12)
    head = node('head', 0, .88, .4, b, coll)
    blob('skull', fur, .32, .3, .32, 0, 0, 0, head, coll, seg=18)
    blob('nose', mat('bunny-nose', '#ff8fb0', rough=.4), .06, .05, .04, 0, -.06, .32, head, coll, seg=8)
    for s in (-1, 1):
        blob(f'cheek-{s:+d}', mat('blush', '#ffb3cc', rough=.5), .07, .05, .03, s * .19, -.07, .27, head, coll, seg=8)
    eyes('', .08, .15, 0, .06, .26, head, coll, turn=.25)
    for s, side in ((-1, 'L'), (1, 'R')):
        e = node(f'ear-{side}', s * .14, .25, -.05, head, coll, rot=(0, 0, -s * .12))
        blob(f'ear-{side}-outer', fur, .08, .36, .06, 0, .32, 0, e, coll, seg=12)
        blob(f'ear-{side}-inner', pink, .05, .27, .03, 0, .32, .035, e, coll, seg=10)
        blob(f'foot-{side}', fur, .13, .1, .24, s * .24, .1, .3, root, coll, seg=12)
    fw.swatches([f'var-{v}' for v in BUNNY], root, coll)
    return root


def hop(root, seconds):
    """Two bunny hops a loop (1.2 s): crouch, jump, ears flop back on landing."""
    def pose(O, t):
        h = (2 * t / seconds) % 1
        air = max(0, math.sin(TAU * h * .5 / .6)) if h < .6 else 0
        crouch = max(0, math.sin(math.pi * (h - .6) / .4)) if h >= .6 else 0
        O['body'].location = P(0, .5 * air - .06 * crouch, 0)
        O['body'].rotation_quaternion = Q(-.25 * air + .1 * crouch, 0, 0)
        O['body'].scale = (1 + .06 * crouch, 1 - .1 * crouch, 1)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'ear-{side}'].rotation_quaternion = Q(-.5 * air + .25 * crouch, 0, -s * (.12 + .25 * crouch))
        b = K.blink(t, seconds, .8)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('hop', root, seconds, pose)


def characters():
    return [
        dict(name='unicorn', build=unicorn, clips=[('gallop', gallop, 1.5)], origin='feet',
             variants=[f'var-{v}' for v in HERD],
             preview=dict(clip='gallop', frame=8, cam=((8, -7, 3.6), (0, -.3, 2.4)), ortho=5.6, w=800, h=800)),
        dict(name='pegasus', build=pegasus, clips=[('fly', fly, 1.5)], origin='feet',
             preview=dict(clip='fly', frame=0, cam=((6, -8, 6), (0, -.3, 2.6)), ortho=8, w=900, h=800)),
        dict(name='bunny', build=bunny, clips=[('hop', hop, 1.2)], origin='feet',
             variants=[f'var-{v}' for v in BUNNY],
             preview=dict(clip='hop', frame=0, cam=((3, -6, 1.6), (0, 0, .75)), ortho=1.9, w=700, h=800)),
    ]


def poster(roots):
    spots = {'unicorn': ((-3.6, 1.5, 0), .75, 'gallop', 8), 'pegasus': ((4.2, 7, 2.4), -.8, 'fly', 0),
             'bunny': ((1.4, -3.2, 0), -.4, 'hop', 0)}
    for name, (loc, rz, clipname, fr) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, fr)
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    return dict(cam=(0, -16, 3.6), target=(0, 0, 2.6), lens=36, frame=8, light=8.0,
                bg=[(0, '#6fb0ff'), (.35, '#c4b6ff'), (.55, '#ffd1ec'), (.64, '#fff3d0'), (.66, '#c8f0c0'), (1, '#92dc98')],
                rim=('#ffd1ec', '#fff3d0'))
