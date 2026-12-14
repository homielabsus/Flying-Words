"""Coral Reef 3D: clownfish, tang, puffer, turtle, whale, octopus, jellyfish,
crab and submarine (def3D('reef3d'), index.html ~7634).

Same parts, sizes and pivots as the code. Changes: fins and tails are thin
shaped fins instead of squashed cones; the tang gets aqua fins and pale spots
(as in 2D) so blue-with-a-yellow-tail does not read as a known film fish;
the jellyfish's three colours are var- materials; see-through domes are
opaque pastel. Corals, weeds, beams and bubbles are scenery."""
import math
from mathutils import Vector
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, spike, pole, flat, dome, eyes, chain

TAU = 2 * math.pi
TAIL = [(0, 0), (.55, -.5), (.5, -.85), (.12, -.62), (0, -.6), (-.12, -.62), (-.5, -.85), (-.55, -.5)]
DORSAL = [(0, .35), (.5, .1), (.45, -.35), (0, -.45)]


def fish(coll, name, body_c, fin_c, stripe_c=None, spot_c=None):
    body_m = mat(f'{name}-body', body_c, rough=.38)
    fin_m = mat(f'{name}-fin', fin_c, rough=.4)
    root = node(name, coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', body_m, .42, .5, .95, 0, 0, 0, b, coll, seg=24)
    if stripe_c:
        white = mat('stripe', stripe_c, rough=.38)
        blob('band-front', white, .445, .515, .1, 0, 0, .32, b, coll, seg=20)
        blob('band-back', white, .405, .465, .09, 0, 0, -.3, b, coll, seg=20)
    if spot_c:
        sp = mat(f'{name}-spot', spot_c, rough=.38)
        for s in (-1, 1):
            for i, (y, z) in enumerate(((.18, -.1), (-.12, -.35), (.05, -.55))):
                blob(f'spot-{s:+d}-{i}', sp, .04, .1, .1, s * .37 * math.sqrt(max(0, 1 - (y / .5) ** 2 - (z / .95) ** 2)),
                     y, z, b, coll, seg=10)
    tail = node('tail', 0, 0, -.88, b, coll)
    flat('tail-fin', fin_m, TAIL, 0, 0, 0, tail, coll, rot=(0, 0, math.pi / 2), thick=.06)
    flat('dorsal-fin', fin_m, DORSAL, 0, .45, -.05, b, coll, rot=(0, 0, math.pi / 2), thick=.05)
    for s, side in ((-1, 'L'), (1, 'R')):
        f = node(f'fin-{side}', s * .38, -.12, .2, b, coll)
        blob(f'fin-{side}-blade', fin_m, .25, .05, .16, s * .2, 0, -.05, f, coll, seg=12)
    eyes('', .16, .36, 0, .14, .55, b, coll, turn=.9)
    return root


def swim(root, seconds):
    """Tail wags, body sways, fins paddle (1 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['tail'].rotation_quaternion = Q(0, .5 * math.sin(2 * u), 0)
        O['body'].rotation_quaternion = Q(0, -.1 * math.sin(2 * u), .04 * math.sin(u))
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'fin-{side}'].rotation_quaternion = Q(0, s * .4 * math.sin(2 * u + 1), s * .2)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('swim', root, seconds, pose)


def clownfish(coll):
    return fish(coll, 'clownfish', '#ff7a2a', '#ff9a4a', stripe_c='#ffffff')


def tang(coll):
    return fish(coll, 'tang', '#2f6bff', '#4fe0d0', spot_c='#9fd8ff')


def puffer(coll):
    yellow = mat('puffer', '#ffe14d', rough=.4)
    white = mat('puffer-belly', '#ffffff', rough=.45)
    spine = mat('puffer-spine', '#ff9a2a', rough=.4)
    mouth = mat('puffer-mouth', '#ff5f7a', rough=.4)
    root = node('puffer', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('ball', yellow, 1, 1, 1, 0, 0, 0, b, coll, seg=28)
    blob('belly', white, .8, .7, .8, 0, -.28, .1, b, coll)
    gold = math.pi * (3 - math.sqrt(5))
    for i in range(22):
        y = 1 - 2 * (i + .5) / 22
        r = math.sqrt(1 - y * y)
        d = Vector((math.cos(gold * i) * r, y, math.sin(gold * i) * r))
        if d.z > .75 and abs(d.y) < .5:
            continue  # keep the face clear
        o = spike(f'spine-{i}', spine, .1, .4, *(d * 1.12), b, coll, seg=6)
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(P(*d)))
    eyes('', .24, .42, 0, .3, .82, b, coll)
    blob('mouth', mouth, .16, .1, .1, 0, -.12, .98, b, coll, seg=12)
    tail = node('tail', 0, 0, -1, b, coll)
    flat('tail-fin', spine, [(u * .8, v * .7) for u, v in TAIL], 0, 0, 0, tail, coll, rot=(0, 0, math.pi / 2), thick=.06)
    return root


def puff(root, seconds):
    """Puffs up, holds, and lets the air out, tail fluttering (3 s loop)."""
    def pose(O, t):
        q = t / seconds
        k = 1 + .22 * math.sin(math.pi * min(1, q / .8)) ** 2
        O['body'].scale = (k, k, k)
        O['body'].location = P(0, .15 * math.sin(TAU * q), 0)
        O['tail'].rotation_quaternion = Q(0, .5 * math.sin(TAU * 4 * q), 0)
        b = K.blink(t, seconds, at=.85)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('puff', root, seconds, pose)


def turtle(coll):
    TG = mat('turtle-skin', '#4fbf6a', rough=.42)
    TS = mat('turtle-shell', '#2f8f55', rough=.38)
    plast = mat('turtle-belly', '#ffe9a8', rough=.45)
    bump = mat('turtle-plate', '#6fd98a', rough=.4)
    root = node('turtle', coll=coll)
    dome('shell', TS, 1, 0, 0, 0, root, coll, frac=.5, scale=(1.5, .85, 1.9), seg=28)
    blob('plastron', plast, 1.4, .25, 1.8, 0, -.05, 0, root, coll)
    for k in range(7):
        if k < 6:
            a = k * TAU / 6
            blob(f'plate-{k}', bump, .36, .1, .36, .85 * math.cos(a), .55, 1.05 * math.sin(a), root, coll,
                 rot=(-.55 * math.sin(a), 0, .55 * math.cos(a)), seg=12)
        else:
            blob('plate-top', bump, .36, .1, .36, 0, .82, 0, root, coll, seg=12)
    head = node('head', 0, .1, 1.95, root, coll)
    blob('head-ball', TG, .5, .45, .6, 0, 0, .25, head, coll)
    eyes('', .16, .34, 0, .18, .52, head, coll, turn=.4)
    for i, (q0, q1, q2, q3) in enumerate(((-1, 1, 1.5, .9), (1, 1, 1.5, .9), (-1, -1, .9, .6), (1, -1, .9, .6))):
        f = node(f'flipper-{i}', q0 * 1.3, -.05, q1 * 1.1, root, coll)
        blob(f'flipper-{i}-blade', TG, q2, .1, q3 * .5, q0 * q2 * .8, 0, q1 * .2, f, coll, seg=14)
    return root


def turtle_swim(root, seconds):
    """Front flippers row, back flippers steer, the head nods (2.8 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        for i, s in enumerate((-1, 1, -1, 1)):
            if i < 2:
                O[f'flipper-{i}'].rotation_quaternion = Q(0, 0, s * .45 * math.sin(u))
            else:
                O[f'flipper-{i}'].rotation_quaternion = Q(0, 0, s * .2 * math.sin(u + 1.5))
        O['head'].rotation_quaternion = Q(.12 * math.sin(u), 0, 0)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('swim', root, seconds, pose)


def whale(coll):
    WB = mat('whale', '#4a7fd8', rough=.38)
    belly = mat('whale-belly', '#dff0ff', rough=.42)
    ink = mat('ink', '#1b1b3a', rough=.3)
    root = node('whale', coll=coll)
    wb = node('body', parent=root, coll=coll)
    blob('torso', WB, 3.2, 3, 7.5, 0, 0, 0, wb, coll, seg=32)
    blob('belly', belly, 2.9, 2.2, 6.6, 0, -.9, .5, wb, coll, seg=28)
    eyes('', .4, 2.6, 0, .2, 4.6, wb, coll, turn=1.1)
    K.torus('smile', ink, 1.1, .07, 0, -.55, 6.75, wb, coll, rot=(-.2, 0, math.pi), arc=math.pi * .7, seg=(16, 6))
    blob('blowhole', ink, .25, .08, .18, 0, 2.95, 2.2, wb, coll, seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        f = node(f'flipper-{side}', s * 2.8, -1.4, 2, wb, coll)
        blob(f'flipper-{side}-blade', WB, 2.2, .25, 1, s * .9, 0, 0, f, coll, rot=(0, 0, -s * .5))
    js = chain('tail-', wb, 3, 0, .1, -1.9, coll, 0, .3, -6.6)
    for k, j in enumerate(js):
        blob(f'tail-ball-{k}', WB, 1.7 - .5 * k, 1.5 - .45 * k, 1.4, 0, 0, 0, j, coll)
    for s in (-1, 1):
        blob(f'fluke-{s:+d}', WB, 2.4, .22, 1.2, s * 2, 0, -1.4, js[2], coll, rot=(0, s * .5, 0))
    return root


def whale_swim(root, seconds):
    """A slow tail beat and a gentle body roll (4 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        for k in range(3):
            O[f'tail-{k}'].rotation_quaternion = Q(.22 * math.sin(u - .7 * k), 0, 0)
        O['body'].rotation_quaternion = Q(.06 * math.sin(u + .8), 0, 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'flipper-{side}'].rotation_quaternion = Q(0, 0, s * .15 * math.sin(u))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('swim', root, seconds, pose)


def octopus(coll):
    OC = mat('octo', '#c77bff', rough=.4)
    OC2 = mat('octo-light', '#ff9ad8', rough=.4)
    mouth = mat('octo-mouth', '#7a2a9a', rough=.4)
    root = node('octopus', coll=coll)
    head = node('head', 0, 1.2, 0, root, coll)
    blob('mantle', OC, 1.25, 1.45, 1.25, 0, .5, 0, head, coll, seg=28)
    eyes('', .34, .52, 0, .35, 1.02, head, coll)
    blob('mouth', mouth, .22, .1, .08, 0, -.2, 1.2, head, coll, seg=12)
    for s in (-1, 1):
        blob(f'cheek-{s:+d}', OC2, .2, .13, .08, s * .85, -.05, .92, head, coll, seg=10)
    for k in range(8):
        base = node(f'arm-{k}-base', 0, .55, 0, root, coll, rot=(0, k * TAU / 8 + .2, 0))
        js = chain(f'arm-{k}-', base, 6, .62, -.1, 0, coll, .85, 0, 0)
        for n, j in enumerate(js):
            r = .55 - .05 * n  # stretched along the arm so the beads touch
            blob(f'arm-{k}-ball-{n}', OC2 if n % 2 else OC, r, .38 - .04 * n, .38 - .04 * n, .05, 0, 0, j, coll, seg=12)
    return root


def wiggle(root, seconds):
    """Arms ripple, one waves hello; the head bobs and tilts (3.3 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['head'].location = P(0, 1.2 + .12 * math.sin(2 * u), 0)
        O['head'].rotation_quaternion = Q(0, 0, .08 * math.sin(u))
        for k in range(8):
            for n in range(6):
                z = (.3 if n else -.5) + .32 * math.sin(u - .7 * n + 1.3 * k)
                if k == 1 and n < 3:
                    z += .5 + .3 * math.sin(3 * u)
                O[f'arm-{k}-{n}'].rotation_quaternion = Q(0, 0, z)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('wiggle', root, seconds, pose)


JELLY = {'pink': '#ff9ad8', 'blue': '#9ad8ff', 'lilac': '#d8b4ff'}


def jelly(coll):
    for v, c in JELLY.items():
        mat(f'var-{v}', c, rough=.2)
    m = bpy_mat('var-pink')
    inner = mat('jelly-glow', '#ffffff', rough=.3, emit='#fff0fb')
    root = node('jelly', coll=coll)
    d = node('dome', parent=root, coll=coll)
    dome('bell', m, 1.3, 0, 0, 0, d, coll, frac=.55, seg=28)
    blob('glow', inner, .6, .5, .6, 0, .3, 0, d, coll, seg=16)
    eyes('', .16, .32, 0, .45, 1.02, root, coll)
    for k in range(6):
        a = k * TAU / 6
        js = chain(f'leg-{k}-', root, 4, 0, -.85, 0, coll, .7 * math.cos(a), -.2, .7 * math.sin(a))
        for n, j in enumerate(js):
            pole(f'leg-{k}-pole-{n}', m, .08 - .012 * n, .85, 0, -.42, 0, j, coll, seg=8)
    import fw
    fw.swatches([f'var-{v}' for v in JELLY], root, coll)
    return root


def bpy_mat(name):
    import bpy
    return bpy.data.materials[name]


def pulse(root, seconds):
    """The bell squeezes and relaxes, tentacles trail (3.2 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        p = math.sin(u)
        O['dome'].scale = (1 + .14 * p, 1 + .14 * p, 1 - .12 * p)
        for k in range(6):
            for n in range(4):
                O[f'leg-{k}-{n}'].rotation_quaternion = Q(.2 * math.sin(u - .8 * n + k), 0, .2 * math.cos(u - .8 * n + k))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('pulse', root, seconds, pose)


def crab(coll):
    CR = mat('crab', '#ff4d4d', rough=.4)
    root = node('crab', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('shell', CR, .8, .45, .6, 0, .55, 0, b, coll)
    white = mat('eye-white', '#ffffff', rough=.25)
    ink = mat('ink', '#1b1b3a', rough=.3)
    for s, side in ((-1, 'L'), (1, 'R')):
        pole(f'stalk-{side}', CR, .05, .45, s * .28, 1.05, .3, b, coll, seg=8)
        e = node(f'eye-{side}', s * .28, 1.32, .32, b, coll)
        blob(f'eye-{side}-white', white, .15, .15, .15, 0, 0, 0, e, coll, seg=12)
        blob(f'eye-{side}-pupil', ink, .08, .08, .06, 0, .01, .11, e, coll, seg=10)
        a = node(f'claw-{side}', s * .8, .6, .25, b, coll)
        blob(f'arm-{side}', CR, .3, .14, .14, s * .28, .1, .2, a, coll, seg=12)
        c = node(f'pincer-{side}', s * .6, .2, .35, a, coll)
        blob(f'claw-{side}-ball', CR, .32, .26, .3, 0, 0, 0, c, coll, seg=14)
        blob(f'claw-{side}-tip', CR, .1, .24, .2, s * .1, .28, .1, c, coll, seg=10)
    for k in range(6):
        s = -1 if k < 3 else 1
        leg = node(f'leg-{k}', s * .7, .45, .25 - (k % 3) * .3, b, coll)
        pole(f'leg-{k}-pole', CR, .06, .7, s * .25, -.2, 0, leg, coll, rot=(0, 0, s * .9), seg=8)
    blob('smile', ink, .18, .04, .04, 0, .42, .58, b, coll, seg=10)
    return root


def scuttle(root, seconds):
    """Legs patter, claws snap open and shut (2.1 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, .06 * abs(math.sin(4 * u)), 0)
        O['body'].rotation_quaternion = Q(0, 0, .05 * math.sin(4 * u))
        for k in range(6):
            s = -1 if k < 3 else 1
            O[f'leg-{k}'].rotation_quaternion = Q(0, 0, .3 * math.sin(4 * u + 2.1 * k))
        for i, (s, side) in enumerate(((-1, 'L'), (1, 'R'))):
            o = max(0, math.sin(u + 2 * i))
            O[f'claw-{side}'].rotation_quaternion = Q(0, 0, -s * (.2 + .35 * o))
            O[f'claw-{side}'].location = P(s * .8, .6 + .25 * max(0, math.sin(u / 2 * 2 + 3 * i)), .25)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, b, 1)
    K.clip('scuttle', root, seconds, pose)


def sub(coll):
    SY = mat('sub-yellow', '#ffd23f', rough=.35)
    metal = mat('sub-metal', '#8f96a8', rough=.3, metal=.4)
    glass = mat('sub-glass', '#9fe9ff', rough=.1, emit='#2a8fb0')
    prop_m = mat('sub-prop', '#ff5f6d', rough=.4)
    root = node('sub', coll=coll)
    hull = node('hull', parent=root, coll=coll)
    blob('hull-body', SY, 1.5, 1.4, 3.4, 0, 0, 0, hull, coll, seg=28)
    block('tower', SY, 1.3, 1.1, 1.5, 0, 1.5, .2, hull, coll, bevel=.4)
    pole('periscope', metal, .12, 1.3, 0, 2.6, .4, hull, coll, seg=10)
    block('periscope-cap', metal, .2, .2, .5, 0, 3.2, .6, hull, coll, bevel=.06)
    for z in (1.6, .2, -1.2):
        for s in (-1, 1):
            blob(f'porthole-{s:+d}-{z}', metal, .12, .5, .5, s * 1.36, .15, z, hull, coll, seg=14)
            blob(f'glass-{s:+d}-{z}', glass, .1, .38, .38, s * 1.42, .15, z, hull, coll, seg=12)
    blob('front-window', glass, .6, .5, .2, 0, .2, 3.32, hull, coll, seg=16)
    prop = node('prop', 0, 0, -3.5, hull, coll)
    block('blade-a', prop_m, 1.9, .28, .1, 0, 0, 0, prop, coll, bevel=.05)
    block('blade-b', prop_m, .28, 1.9, .1, 0, 0, 0, prop, coll, bevel=.05)
    blob('hub', metal, .2, .2, .2, 0, 0, 0, prop, coll, seg=10)
    return root


def cruise(root, seconds):
    """Propeller spins, the hull rolls a little (2.1 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['prop'].rotation_quaternion = Q(0, 0, 3 * u)
        O['hull'].rotation_quaternion = Q(0, 0, .04 * math.sin(u))
    K.clip('cruise', root, seconds, pose)


def characters():
    def pv(clip, fr, cam, tgt, ortho, w=800, h=700):
        return dict(clip=clip, frame=fr, cam=(cam, tgt), ortho=ortho, w=w, h=h)
    return [
        dict(name='clownfish', build=clownfish, clips=[('swim', swim, 1.0)], origin='center',
             preview=pv('swim', 7, (6, -5, 1.5), (0, 0, 0), 2.8)),
        dict(name='tang', build=tang, clips=[('swim', swim, 1.0)], origin='center',
             preview=pv('swim', 7, (6, -5, 1.5), (0, 0, 0), 2.8)),
        dict(name='puffer', build=puffer, clips=[('puff', puff, 3.0)], origin='center',
             preview=pv('puff', 30, (4, -8, 2), (0, 0, 0), 3.4)),
        dict(name='turtle', build=turtle, clips=[('swim', turtle_swim, 2.8)], origin='center',
             preview=pv('swim', 10, (5, -7, 5), (0, 0, 0), 5.6)),
        dict(name='whale', build=whale, clips=[('swim', whale_swim, 4.0)], origin='center',
             preview=pv('swim', 20, (14, -14, 6), (0, 0, 0), 20, 1000, 700)),
        dict(name='octopus', build=octopus, clips=[('wiggle', wiggle, 3.3)], origin='ground',
             preview=pv('wiggle', 20, (5, -9, 4), (0, 0, 1.4), 7.5)),
        dict(name='jelly', build=jelly, clips=[('pulse', pulse, 3.2)], origin='center',
             variants=[f'var-{v}' for v in JELLY], preview=pv('pulse', 20, (3, -9, 2), (0, 0, -1.2), 5.2, 700, 900)),
        dict(name='crab', build=crab, clips=[('scuttle', scuttle, 2.1)], origin='ground',
             preview=pv('scuttle', 10, (2.5, -6, 2.5), (0, 0, .7), 3.6)),
        dict(name='sub', build=sub, clips=[('cruise', cruise, 2.1)], origin='center',
             preview=pv('cruise', 10, (10, -7, 3), (0, 0, .6), 8.5, 900, 700)),
    ]


def poster(roots):
    spots = {
        'whale': ((-11, 34, 13), 1.57, 'swim'), 'sub': ((15, 32, 13.5), -1.4, 'cruise'),
        'turtle': ((-7.5, 2, 3.6), .9, 'swim'), 'jelly': ((4.4, 4, 5.6), 0, 'pulse'),
        'octopus': ((-2.6, 0, -1.4), .2, 'wiggle'), 'crab': ((2.8, -2.5, -1.3), -.4, 'scuttle'),
        'puffer': ((6.6, -1, 1.6), -.6, 'puff'), 'clownfish': ((-6.2, -2, 1.6), 1.2, 'swim'),
        'tang': ((1.2, 3, 4.2), -1.3, 'swim'),
    }
    for name, (loc, rz, clipname) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, 12)
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    return dict(cam=(0, -24, 3.5), target=(0, 2, 2.6), lens=34, frame=12, light=9.0,
                bg=[(0, '#7fe0f0'), (.25, '#2fb4dc'), (.6, '#1487c4'), (.82, '#0c5f9e'), (.84, '#dcc98c'), (1, '#c9b27a')],
                rim=('#cff6ff', '#9ad8ff'))
