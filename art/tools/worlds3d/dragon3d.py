"""Dragon Sky 3D: the dragon (def3D('dragon3d'), index.html ~7420).

The code strings 36 loose beads along a flight path behind a head drawn at
scale 1.3. As one GLB the dragon is the head plus a chain of 30 bead joints
trailing back along -Z (page), each bead the code's size and colours, so the
page can move the root along its path while the clips ripple the body. The
wings hang on bead 4 (the code's torso). Fire is a hidden node that the roar
clip grows. The castle island and clouds are scenery and stay in the code."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, spike, pole, flat

TAU = 2 * math.pi
N = 30          # bead joints
STEP = 1.0      # distance between beads
HS = 1.3        # the code's head scale, baked in
WING = [(0, 0), (1.4, 2.2), (4.8, 2.9), (4.1, 1.5), (3.2, .9), (2.9, -.2), (1.9, .1), (1.5, -.9), (0, -.8)]


def bead_r(k):
    f = k / (N - 1)
    return (.78 + .06 * k if k < 4 else 1.02) * (.42 + .58 * (1 - f) ** .8)


def dragon(coll):
    g1 = mat('scale-a', '#43c06a', rough=.38)
    g2 = mat('scale-b', '#35a85c', rough=.38)
    belly = mat('belly', '#ffe08a', rough=.42)
    orange = mat('spines', '#ff7a3d', rough=.4)
    mouth = mat('mouth', '#ff5f7a', rough=.4)
    white = mat('eye-white', '#ffffff', rough=.25)
    ink = mat('ink', '#1b1b3a', rough=.3)
    wing_m = mat('wing', '#ff8f5a', rough=.45)
    fire_a = mat('fire-core', '#fff0a0', rough=.5, emit='#fff0a0')
    fire_b = mat('fire', '#ff7a2d', rough=.5, emit='#ff7a2d')
    root = node('dragon', coll=coll)

    # head (the code's head group, scale 1.3 baked in)
    S = HS
    head = node('head', parent=root, coll=coll)
    blob('skull', g1, 1.25 * S, 1.1 * S, 1.35 * S, 0, 0, 0, head, coll, seg=24)
    block('snout', g1, 1.5 * S, .75 * S, 1.5 * S, 0, -.05 * S, 1.35 * S, head, coll, bevel=.32 * S)
    block('chin', belly, 1.4 * S, .28 * S, 1.45 * S, 0, -.5 * S, 1.3 * S, head, coll, bevel=.12 * S)
    jaw = node('jaw', 0, -.62 * S, .6 * S, head, coll)
    block('jaw-box', g2, 1.25 * S, .26 * S, 1.4 * S, 0, -.1 * S, .7 * S, jaw, coll, bevel=.1 * S)
    block('tongue', mouth, .8 * S, .08 * S, 1.0 * S, 0, .05 * S, .75 * S, jaw, coll, bevel=.03 * S)
    for s, side in ((-1, 'L'), (1, 'R')):
        e = node(f'eye-{side}', s * .62 * S, .62 * S, .62 * S, head, coll)
        blob(f'eye-{side}-white', white, .42 * S, .42 * S, .42 * S, 0, 0, 0, e, coll, seg=16)
        blob(f'eye-{side}-pupil', ink, .22 * S, .22 * S, .2 * S, .06 * s * S, .04 * S, .34 * S, e, coll, seg=12)
        blob(f'eye-{side}-shine', white, .08 * S, .08 * S, .06 * S, 0, .14 * S, .52 * S, e, coll, seg=8)
        spike(f'horn-{side}', belly, .22 * S, 1.3 * S, s * .55 * S, 1.25 * S, -.5 * S, head, coll, rot=(-.6, 0, -s * .25))
        blob(f'nostril-{side}', ink, .1 * S, .08 * S, .06 * S, s * .35 * S, .22 * S, 2.08 * S, head, coll, seg=8)
        spike(f'ear-{side}', orange, .3 * S, .8 * S, s * 1.15 * S, .5 * S, -.2 * S, head, coll, rot=(0, 0, -s * 1.2), seg=6)
        spike(f'fang-{side}', white, .09 * S, .3 * S, s * .5 * S, -.52 * S, 1.85 * S, head, coll, rot=(math.pi, 0, 0), seg=8)
    fire = node('fire', 0, -.45 * S, 2.4 * S, head, coll)
    for i in range(4):  # a tapering plume: a hot core inside an orange sheath
        r = (.22 + .1 * i) * S
        blob(f'flame-{i}', fire_b, r, r, r * 1.6, 0, 0, (.3 + .75 * i) * S, fire, coll, seg=12)
        blob(f'flame-core-{i}', fire_a, r * .62, r * .62, r * 1.2, 0, 0, (.3 + .75 * i) * S + .05, fire, coll, seg=10)
    fire.scale = (.001, .001, .001)  # hidden until the roar

    # body: a chain of beads trailing back from the head
    prev = node('bead-0', 0, 0, -1.25, root, coll)
    beads = [prev]
    for k in range(1, N):
        prev = node(f'bead-{k}', 0, 0, -STEP, prev, coll)
        beads.append(prev)
    for k, b in enumerate(beads):
        r = bead_r(k)
        blob(f'bead-{k}-ball', g1 if k % 2 else g2, r, r, r, 0, 0, 0, b, coll, seg=12)
        blob(f'bead-{k}-belly', belly, .8 * r, .8 * r, .86 * r, 0, -.32 * r, 0, b, coll, seg=8)
        if k % 2 == 0 and k < N - 2:
            spike(f'bead-{k}-spine', orange, .34 * r, 1.05 * r, 0, 1.1 * r, 0, b, coll, seg=4)
    spike('tail-tip', orange, .5, 1.2, 0, 0, -.6, beads[-1], coll, rot=(-math.pi / 2, 0, 0), seg=4)

    # wings on bead 4, the code's torso
    for s, side in ((-1, 'L'), (1, 'R')):
        w = node(f'wing-{side}', s * .6, .5, 0, beads[4], coll)
        flat(f'wing-{side}-skin', wing_m, [(u, -v) for u, v in WING], 0, 0, 0, w, coll, sx=s, s=1.7, thick=.08)
        pole(f'wing-{side}-spar', orange, .1, 9.4, s * 4.05, .02, -2.45, w, coll, rot=(math.pi / 2, 0, s * 1.03),
             seg=6, r2=.16)
    return root


def _body(O, u, amp=1.0):
    """The ripple, wings and head bob shared by both clips (u is 0..2pi)."""
    O['head'].location = P(0, .35 * math.sin(2 * u) * amp, 0)
    for k in range(N):
        O[f'bead-{k}'].rotation_quaternion = Q(.07 * amp * math.sin(2 * u - .42 * k - .4), .04 * amp * math.sin(u - .3 * k), 0)
    for s, side in ((-1, 'L'), (1, 'R')):
        O[f'wing-{side}'].rotation_quaternion = Q(-.3, s * .15 * math.cos(3 * u), s * (.55 + .62 * math.sin(3 * u)))


def fly(root, seconds):
    """Flying in place (3.6 s loop): the body ripples, the wings flap three
    times, the head bobs and rolls."""
    def pose(O, t):
        u = TAU * t / seconds
        _body(O, u)
        O['head'].rotation_quaternion = Q(.06 * math.sin(2 * u), 0, .12 * math.sin(u))
        O['jaw'].rotation_quaternion = Q(.12 + .12 * math.sin(2 * u), 0, 0)
        k = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, k)
    K.clip('fly', root, seconds, pose)


def roar(root, seconds):
    """Head up, jaw wide, a burst of fire, then back (2.4 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        _body(O, u, .6)
        q = t / seconds
        open_ = math.sin(math.pi * min(1, max(0, (q - .1) / .75))) ** .6
        O['head'].rotation_quaternion = Q(-.25 * open_, 0, 0)
        O['jaw'].rotation_quaternion = Q(.12 + .55 * open_, 0, 0)
        f = max(0.001, min(1, (open_ - .25) / .5)) if open_ > .25 else .001
        flick = 1 + .12 * math.sin(TAU * 9 * q)
        O['fire'].scale = (f * flick, f * flick, f)
    K.clip('roar', root, seconds, pose)


def characters():
    return [dict(name='dragon', build=dragon, clips=[('fly', fly, 3.6), ('roar', roar, 2.4)], origin='head',
                 preview=dict(clip='roar', frame=40, cam=((30, 2, 10), (0, 12, 0)), ortho=36, w=1100, h=700,
                              rim=('#ffd9a0', '#ff8f5a')))]


def poster(roots):
    K.show_clip(roots['dragon'], 'roar', 30)
    d = roots['dragon']
    d.rotation_mode = 'XYZ'
    d.rotation_euler = (0, 0, math.radians(-55))
    return dict(cam=(4, -32, 13), target=(7, 4, 1), lens=36, frame=30, light=11.0,
                bg=[(0, '#231a63'), (.3, '#6a3a9c'), (.55, '#e0688f'), (.75, '#ffb36b'), (.88, '#ffe6a3'), (1, '#ffc7a0')],
                rim=('#ffd9a0', '#ff8f5a'))
