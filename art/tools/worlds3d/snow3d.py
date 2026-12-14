"""Penguin Party 3D: the penguin, polar bear, seal and snowman
(def3D('snow3d'), index.html ~7750).

Same parts, sizes, colours and pivots as the code. The code gives each
penguin one extra (pink mohawk, red scarf, blue cap, yellow cheeks or none):
the penguin GLB carries all four as nodes named extra-mohawk, extra-scarf,
extra-cap and extra-cheeks, for the page to show one or none. The seal's
striped ball is part of the seal. The igloo, pines, ramp and ice are scenery."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, spike, pole, eyes, torus

TAU = 2 * math.pi
EXTRAS = ('extra-mohawk', 'extra-scarf', 'extra-cap', 'extra-cheeks')


def penguin(coll):
    BK = mat('penguin-black', '#2a2f45', rough=.38)
    WH = mat('penguin-white', '#ffffff', rough=.42)
    OR = mat('penguin-orange', '#ffa520', rough=.4)
    root = node('penguin', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', BK, .58, .82, .52, 0, .9, 0, b, coll, seg=24)
    blob('belly', WH, .44, .64, .3, 0, .82, .26, b, coll)
    head = node('head', 0, 1.78, 0, b, coll)
    blob('head-ball', BK, .44, .42, .44, 0, 0, 0, head, coll)
    blob('face', WH, .3, .27, .2, 0, -.04, .28, head, coll, seg=16)
    spike('beak', OR, .12, .34, 0, -.06, .52, head, coll, rot=(math.pi / 2, 0, 0), seg=10)
    eyes('', .11, .17, 0, .08, .36, head, coll)
    for s, side in ((-1, 'L'), (1, 'R')):
        f = node(f'flipper-{side}', s * .55, 1.3, 0, b, coll)
        blob(f'flipper-{side}-blade', BK, .12, .5, .28, s * .06, -.42, 0, f, coll, seg=14)
        blob(f'foot-{side}', OR, .2, .07, .32, s * .22, .07, .14, b, coll, seg=12)
    # the code's extras, one per penguin
    e = node('extra-mohawk', parent=head, coll=coll)
    spike('mohawk', mat('mohawk', '#ff5fa8', rough=.4), .3, .7, 0, .68, 0, e, coll, seg=10)
    blob('mohawk-bead', mat('sunny', '#ffd23f', rough=.4), .1, .1, .1, 0, 1.06, 0, e, coll, seg=10)
    e = node('extra-scarf', parent=b, coll=coll)
    red = mat('scarf', '#ff4d6d', rough=.5)
    torus('scarf-ring', red, .42, .11, 0, 1.42, 0, e, coll, rot=(math.pi / 2, 0, 0), seg=(20, 8))
    block('scarf-tail', red, .16, .5, .08, .3, 1.15, .42, e, coll, bevel=.04)
    e = node('extra-cap', parent=head, coll=coll)
    blob('cap', mat('cap', '#3cb4ff', rough=.45), .46, .22, .46, 0, .34, 0, e, coll)
    blob('cap-pompom', WH, .13, .13, .13, 0, .6, 0, e, coll, seg=12)
    e = node('extra-cheeks', parent=b, coll=coll)
    for s in (-1, 1):
        blob(f'cheek-{s:+d}', mat('sunny', '#ffd23f', rough=.4), .16, .12, .08, s * .15, 1.42, .44, e, coll, seg=12)
    return root


def _blink(O, t, seconds, at=.55):
    b = K.blink(t, seconds, at)
    O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)


def skate(root, seconds):
    """Leaning into the turn, flippers out for balance (2.1 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].rotation_quaternion = Q(.12, 0, .2 + .06 * math.sin(u))
        for i, (s, side) in enumerate(((-1, 'L'), (1, 'R'))):
            O[f'flipper-{side}'].rotation_quaternion = Q(0, 0, s * (.9 + .25 * math.sin(u + 2 * i)))
        O['head'].rotation_quaternion = Q(0, .3 * math.sin(u), 0)
        _blink(O, t, seconds)
    K.clip('skate', root, seconds, pose)


def spin(root, seconds):
    """A twirl on the spot with two little hops, flippers up (2 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, .25 * abs(math.sin(u)), 0)
        O['body'].rotation_quaternion = Q(0, u, 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'flipper-{side}'].rotation_quaternion = Q(0, 0, s * 2.2)
        _blink(O, t, seconds, .2)
    K.clip('spin', root, seconds, pose)


def slide(root, seconds):
    """Belly slide, flippers paddling (1.4 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, .55 + .03 * math.sin(2 * u), 0)
        O['body'].rotation_quaternion = Q(math.pi / 2, 0, 0)
        O['head'].rotation_quaternion = Q(-.5, 0, 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'flipper-{side}'].rotation_quaternion = Q(0, 0, s * (1.5 + .3 * math.sin(2 * u)))
        _blink(O, t, seconds)
    K.clip('slide', root, seconds, pose)


def bear(coll):
    BW = mat('bear', '#fafcff', rough=.55)
    BS = mat('bear-pale', '#dde8f4', rough=.55)
    ink = mat('ink', '#1b1b3a', rough=.3)
    pink = mat('bear-ear', '#ffc2d8', rough=.5)
    ring = mat('swim-ring', '#3cb4ff', rough=.4)
    root = node('bear', coll=coll)
    blob('torso', BW, 1.7, 1.75, 1.6, 0, 1.65, 0, root, coll, seg=28)
    blob('belly', BS, 1.2, 1.2, .9, 0, 1.45, .85, root, coll)
    for s in (-1, 1):
        blob(f'leg-{s:+d}', BW, .6, .55, 1, s * 1.05, .55, 1.25, root, coll)
        blob(f'pad-{s:+d}', BS, .34, .34, .1, s * 1.05, .55, 2.22, root, coll, seg=12)
    torus('ring', ring, 1, .2, 0, 2.95, .1, root, coll, rot=(math.pi / 2, 0, 0), seg=(28, 10))
    head = node('head', 0, 3.65, .3, root, coll)
    blob('head-ball', BW, 1.05, .95, 1, 0, 0, 0, head, coll, seg=24)
    blob('muzzle', BS, .5, .4, .5, 0, -.2, .8, head, coll)
    blob('nose', ink, .17, .13, .12, 0, -.08, 1.25, head, coll, seg=12)
    eyes('', .14, .4, 0, .2, .86, head, coll)
    for s in (-1, 1):
        blob(f'ear-{s:+d}', BW, .3, .3, .16, s * .75, .75, 0, head, coll, seg=14)
        blob(f'ear-in-{s:+d}', pink, .16, .16, .08, s * .75, .75, .1, head, coll, seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        a = node(f'arm-{side}', s * 1.5, 2.65, .35, root, coll, rot=(0, 0, -.25 if s < 0 else 0))
        blob(f'arm-{side}-ball', BW, .42, .95, .45, 0, -.75, 0, a, coll)
        blob(f'paw-{side}', BS, .3, .2, .3, 0, -1.6, .1, a, coll, seg=12)
    return root


def wave(root, seconds):
    """Waves hello with the right paw, head tilting (2.8 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['arm-R'].rotation_quaternion = Q(0, 0, 2.3 + .45 * math.sin(2 * u))
        O['head'].rotation_quaternion = Q(0, .25 * math.sin(u), .1 * math.sin(u))
        _blink(O, t, seconds)
    K.clip('wave', root, seconds, pose)


def seal(coll):
    SG = mat('seal', '#8f9bb4', rough=.35)
    pale = mat('seal-pale', '#c9d2e2', rough=.4)
    ink = mat('ink', '#1b1b3a', rough=.3)
    root = node('seal', coll=coll)
    sb = node('body', 0, 1.3, 0, root, coll, rot=(-.5, 0, 0))
    blob('torso', SG, .8, .72, 1.9, 0, 0, 0, sb, coll, seg=24)
    blob('belly', pale, .6, .5, 1.5, 0, -.2, .3, sb, coll)
    head = node('head', 0, .35, 1.75, sb, coll, rot=(-.6, 0, 0))
    blob('head-ball', SG, .62, .58, .64, 0, 0, 0, head, coll)
    blob('muzzle', pale, .34, .26, .3, 0, -.12, .46, head, coll, seg=14)
    blob('nose', ink, .1, .08, .08, 0, 0, .74, head, coll, seg=10)
    eyes('', .12, .28, 0, .2, .46, head, coll)
    for s, side in ((-1, 'L'), (1, 'R')):
        f = node(f'flipper-{side}', s * .75, -.3, .7, sb, coll)
        blob(f'flipper-{side}-blade', SG, .5, .1, .3, s * .4, 0, 0, f, coll, seg=14)
        blob(f'tail-{side}', SG, .36, .08, .5, s * .3, .1, -2.05, sb, coll, rot=(0, s * .5, 0), seg=12)
    ball = node('ball', 0, 3.6, 1.75, root, coll)
    cols = ['#ff4d6d', '#ffffff', '#ffd23f', '#3cb4ff', '#ffffff', '#4cd964']
    for i, c in enumerate(cols):  # six coloured segments, like the code's striped ball
        m = mat(f'ball-{i}', c, rough=.35)
        a0 = i * TAU / 6
        o = blob(f'ball-seg-{i}', m, .6, .6, .6, 0, 0, 0, ball, coll, seg=18)
        _keep_wedge(o, a0, a0 + TAU / 6)
    return root


def _keep_wedge(o, a0, a1):
    """Cut a ball down to one wedge between two angles around its up axis."""
    import bmesh
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        a = math.atan2(c.y, c.x) % TAU
        if not (a0 <= a < a1):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me)
    bm.free()


def balance(root, seconds):
    """Bounces the ball on its nose (1.2 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        bn = abs(math.sin(u / 2))
        O['ball'].location = P(0, 3.6 + 1.3 * bn, 1.75)
        O['ball'].rotation_quaternion = Q(u, .5 * math.sin(u), 0)
        O['head'].rotation_quaternion = Q(-.6 - .12 * (1 - bn), 0, 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'flipper-{side}'].rotation_quaternion = Q(0, 0, s * (.3 + .5 * (1 - bn)))
        _blink(O, t, seconds, .3)
    K.clip('balance', root, seconds, pose)


def snowman(coll):
    snow = mat('snow', '#ffffff', rough=.7)
    coal = mat('coal', '#2a2f45', rough=.5)
    carrot = mat('carrot', '#ff8a1a', rough=.45)
    wood = mat('twig', '#6b4226', rough=.6)
    red = mat('scarf', '#ff4d6d', rough=.5)
    root = node('snowman', coll=coll)
    blob('base', snow, 1.5, 1.4, 1.5, 0, 1.2, 0, root, coll, seg=28)
    blob('middle', snow, 1.1, 1.05, 1.1, 0, 3.1, 0, root, coll, seg=24)
    head = node('head', 0, 4.55, 0, root, coll)
    blob('head-ball', snow, .82, .82, .82, 0, 0, 0, head, coll, seg=24)
    spike('carrot', carrot, .14, .8, 0, -.02, 1.1, head, coll, rot=(math.pi / 2, 0, 0), seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        e = node(f'eye-{side}', s * .28, .22, .72, head, coll)
        blob(f'coal-eye-{side}', coal, .1, .1, .08, 0, 0, 0, e, coll, seg=10)
    for k in range(5):
        blob(f'mouth-{k}', coal, .06, .06, .06, (k - 2) * .14, -.3 + .035 * (k - 2) ** 2, .74 - .02 * abs(k - 2), head,
             coll, seg=8)
    pole('hat', coal, .56, .85, 0, 1.1, 0, head, coll, seg=20)
    pole('brim', coal, .9, .08, 0, .7, 0, head, coll, seg=24)
    pole('hat-band', red, .58, .16, 0, .84, 0, head, coll, seg=20)
    torus('scarf-ring', red, .82, .17, 0, 3.95, 0, root, coll, rot=(math.pi / 2, 0, 0), seg=(24, 8))
    block('scarf-tail', red, .3, .9, .12, .45, 3.5, .78, root, coll, bevel=.05)
    for k in range(3):
        blob(f'button-{k}', coal, .1, .1, .1, 0, 2.6 + .5 * k, 1.02 + (.06 if k == 1 else 0), root, coll, seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        a = node(f'arm-{side}', s * 1, 3.3, 0, root, coll)
        pole(f'arm-{side}-stick', wood, .07, 1.7, s * .8, .25, 0, a, coll, rot=(0, 0, -s * 1.25), seg=8)
        pole(f'arm-{side}-twig', wood, .05, .5, s * 1.45, .6, 0, a, coll, rot=(0, 0, -s * .4), seg=6)
    return root


def snowman_wave(root, seconds):
    """Waves a twig arm, head wobbling (1.6 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['arm-R'].rotation_quaternion = Q(0, 0, .5 + .35 * math.sin(2 * u))
        O['head'].rotation_quaternion = Q(0, 0, .06 * math.sin(u))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('wave', root, seconds, pose)


def characters():
    return [
        dict(name='penguin', build=penguin, clips=[('skate', skate, 2.1), ('spin', spin, 2.0), ('slide', slide, 1.4)],
             origin='feet', preview=dict(clip='skate', frame=10, cam=((3, -8, 2.6), (0, 0, 1.25)), ortho=3.2, w=700,
                                         h=800, hide=['extra-mohawk', 'extra-cap', 'extra-cheeks'])),
        dict(name='bear', build=bear, clips=[('wave', wave, 2.8)], origin='feet',
             preview=dict(clip='wave', frame=10, cam=((5, -10, 4), (0, 0, 2.6)), ortho=7, w=800, h=900)),
        dict(name='seal', build=seal, clips=[('balance', balance, 1.2)], origin='feet',
             preview=dict(clip='balance', frame=10, cam=((9, -5, 3), (0, -.6, 2.4)), ortho=6.6, w=800, h=900)),
        dict(name='snowman', build=snowman, clips=[('wave', snowman_wave, 1.6)], origin='feet',
             preview=dict(clip='wave', frame=10, cam=((3, -10, 4), (0, 0, 3)), ortho=7.2, w=800, h=900)),
    ]


def poster(roots):
    for name in ('extra-mohawk', 'extra-cap', 'extra-cheeks'):
        for o in bpy_objs(name):
            o.hide_render = True
    spots = {'snowman': ((-5.4, 3, 0), .3, 'wave'), 'bear': ((5.2, 3.5, 0), -.45, 'wave'),
             'seal': ((1.6, -.5, 0), -.9, 'balance'), 'penguin': ((-1.8, -2.5, 0), .25, 'skate')}
    for name, (loc, rz, clipname) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, 10)
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    return dict(cam=(0, -20, 4.5), target=(0, 0, 2.6), lens=38, frame=10, light=8.0,
                bg=[(0, '#06112e'), (.3, '#10306a'), (.55, '#2f6f9a'), (.7, '#9fd3e6'), (.72, '#dfeef8'), (1, '#eef6fb')],
                rim=('#9fe8ff', '#ffb8e8'))


def bpy_objs(name):
    import bpy
    o = bpy.data.objects[name]
    return [o] + list(o.children_recursive)
