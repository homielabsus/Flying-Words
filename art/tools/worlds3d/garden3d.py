"""Bug Garden 3D: the ladybird, bee, caterpillar, butterfly and snail
(def3D('garden3d'), index.html ~8029).

Same parts, sizes, colours and pivots as the code. The ladybird's shell is
var-red or var-orange, the butterfly's wings var-orange, var-blue or var-pink.
The bee is left at its own size: the page scales it by 1.25. The flowers and
mushrooms are scenery."""
import math
import fw
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, spike, pole, torus, dome, flat, eyes

TAU = 2 * math.pi
LK = '#1b1b3a'


def antennae(parent, coll, y, z, gap, length, tip_m, stalk_m):
    for s, side in ((-1, 'L'), (1, 'R')):
        a = node(f'antenna-{side}', s * gap, y, z, parent, coll, rot=(.5, 0, -s * .35))
        pole(f'antenna-{side}-stalk', stalk_m, .03, length, 0, length / 2, 0, a, coll, seg=6)
        blob(f'antenna-{side}-tip', tip_m, .08, .08, .08, 0, length, 0, a, coll, seg=8)


LADY = {'red': '#ff3b3b', 'orange': '#ff9a2a'}


def ladybird(coll):
    for v, c in LADY.items():
        mat(f'var-{v}', c, rough=.28)
    ink = mat('ink', LK, rough=.3)
    root = node('ladybird', coll=coll)
    b = node('body', parent=root, coll=coll)
    dome('shell', mat('var-red', ''), 1, 0, .35, 0, b, coll, scale=(1.05, .88, 1.25), seg=28)
    blob('underside', ink, 1.0, .2, 1.2, 0, .36, 0, b, coll, seg=20)
    for sx, sy, sz in ((.5, 1, .35), (.68, .78, -.45), (.3, 1.14, -.2)):
        k = 1 / math.sqrt((sx / 1.05) ** 2 + ((sy - .35) / .88) ** 2 + (sz / 1.25) ** 2)
        for s in (-1, 1):
            blob(f'spot-{s:+d}-{sz:+.2f}', ink, .19, .19, .19, s * sx * k, .35 + (sy - .35) * k, sz * k, b, coll, seg=12)
    head = node('head', 0, .58, 1.2, b, coll)
    blob('head-ball', ink, .55, .48, .45, 0, 0, 0, head, coll, seg=18)
    eyes('', .2, .27, 0, .14, .3, head, coll, turn=.3)
    antennae(head, coll, .35, .1, .18, .55, ink, ink)
    for i, (s, z) in enumerate((s, z) for z in (.55, 0, -.55) for s in (-1, 1)):
        g = node(f'leg-{i}', s * .8, .3, z, b, coll)
        pole(f'leg-{i}-pole', ink, .055, .42, s * .1, -.17, 0, g, coll, rot=(0, 0, s * .5), seg=6)
    fw.swatches([f'var-{v}' for v in LADY], root, coll)
    return root


def walk(root, seconds):
    """Six legs patter in a ripple, the shell rocks (three steps a loop)."""
    def pose(O, t):
        u = 3 * TAU * t / seconds
        for i in range(6):
            O[f'leg-{i}'].rotation_quaternion = Q(0, .45 * math.sin(u + 2.1 * i), 0)
        O['body'].rotation_quaternion = Q(0, 0, .04 * math.sin(2 * u))
        O['head'].rotation_quaternion = Q(0, .2 * math.sin(u / 3), 0)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('walk', root, seconds, pose)


def bee(coll):
    yel = mat('bee-yellow', '#ffd23f', rough=.4)
    dark = mat('bee-stripe', '#2a2238', rough=.4)
    ink = mat('ink', LK, rough=.3)
    glass = mat('bee-wing', '#e6f7ff', rough=.1)
    root = node('bee', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', yel, .62, .58, .92, 0, 0, 0, b, coll, seg=24)
    for k, z in enumerate((.2, -.3)):
        f = math.sqrt(1 - (z / .92) ** 2)
        torus(f'stripe-{k}', dark, .6 * f, .09, 0, 0, z, b, coll, seg=(24, 8))
    spike('stinger', dark, .1, .35, 0, 0, -1.05, b, coll, rot=(-math.pi / 2, 0, 0), seg=8)
    head = node('head', 0, .06, .95, b, coll)
    blob('head-ball', ink, .44, .42, .4, 0, 0, 0, head, coll, seg=18)
    eyes('', .17, .2, 0, .1, .25, head, coll, turn=.3)
    for s in (-1, 1):
        blob(f'cheek-{s:+d}', mat('blush', '#ffb3cc', rough=.5), .08, .05, .03, s * .26, -.12, .3, head, coll, seg=8)
    antennae(head, coll, .3, .05, .15, .5, ink, ink)
    for s, side in ((-1, 'L'), (1, 'R')):
        w = node(f'wing-{side}', s * .2, .5, 0, b, coll)
        blob(f'wing-{side}-blade', glass, .72, .04, .4, s * .65, 0, -.1, w, coll, seg=16)
        for k, z in enumerate((.4, 0, -.4)):
            pole(f'leg-{side}-{k}', ink, .04, .35, s * .38, -.6, z, b, coll, rot=(0, 0, -s * .5), seg=6)
    return root


def bee_fly(root, seconds):
    """Hovers with a gentle bob, wings buzzing (1 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, .2 * math.sin(u), 0)
        O['body'].rotation_quaternion = Q(.08 * math.cos(u), 0, .06 * math.sin(u))
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'wing-{side}'].rotation_quaternion = Q(0, 0, s * (.25 + .5 * math.sin(6 * u)))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('fly', root, seconds, pose)


def caterpillar(coll):
    g1 = mat('cat-green', '#4fbf4a', rough=.42)
    g2 = mat('cat-light', '#7dd957', rough=.42)
    dot = mat('cat-dot', '#ffd23f', rough=.4)
    ink = mat('ink', LK, rough=.3)
    root = node('caterpillar', coll=coll)
    z0 = 4.3
    for k in range(9):
        sg = node(f'seg-{k}', 0, .6, z0 - .95 * (k + 1), root, coll)
        blob(f'seg-{k}-ball', g1 if k % 2 == 0 else g2, .6, .6, .55, 0, 0, 0, sg, coll, seg=18)
        blob(f'seg-{k}-dot', dot, .12, .06, .12, 0, .59, 0, sg, coll, seg=8)
        for s in (-1, 1):
            pole(f'seg-{k}-leg-{s:+d}', ink, .06, .3, s * .3, -.55, 0, sg, coll, seg=6)
    head = node('head', 0, .78, z0, root, coll)
    blob('head-ball', g2, .72, .72, .7, 0, 0, 0, head, coll, seg=22)
    eyes('', .17, .27, 0, .18, .58, head, coll, turn=.3)
    blob('smile', ink, .14, .04, .04, 0, -.22, .68, head, coll, seg=8)
    for s in (-1, 1):
        blob(f'cheek-{s:+d}', mat('blush', '#ffb3cc', rough=.5), .1, .07, .04, s * .38, -.12, .55, head, coll, seg=8)
    antennae(head, coll, .62, 0, .25, .55, mat('cat-tip', '#ff7ac6', rough=.4), ink)
    return root


def crawl(root, seconds):
    """A hump ripples from head to tail (1.85 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        for k in range(9):
            O[f'seg-{k}'].location = P(0, .6 + .45 * max(0, math.sin(u - .9 * k)), 4.3 - .95 * (k + 1))
        O['head'].location = P(0, .78 + .25 * max(0, math.sin(u + .9)), 4.3)
        O['head'].rotation_quaternion = Q(-.1 * math.sin(u + .9), .15 * math.sin(u / 1), 0)
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('crawl', root, seconds, pose)


BUTTER = {'orange': '#ff9f1c', 'blue': '#5fa8ff', 'pink': '#ff7ac6'}
def _smooth(pts, rounds=3):
    """Chaikin corner cutting: rounds off a closed outline."""
    for _ in range(rounds):
        out = []
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
            out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        pts = out
    return pts


BWING = _smooth([(0, .2), (.7, 1.1), (1.6, 1.45), (2.0, 1.0), (1.7, .25), (1.0, 0), (1.5, -.5), (1.4, -1.1),
                 (.8, -1.25), (.3, -.8), (0, -.3)])


def butterfly(coll):
    for v, c in BUTTER.items():
        mat(f'var-{v}', c, rough=.35)
    wm = mat('var-orange', '')
    ink = mat('ink', LK, rough=.3)
    white = mat('wing-spot', '#ffffff', rough=.35)
    root = node('butterfly', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', ink, .12, .12, .6, 0, 0, 0, b, coll, seg=14)
    head = node('head', 0, .02, .68, b, coll)
    blob('head-ball', ink, .17, .16, .16, 0, 0, 0, head, coll, seg=14)
    eyes('', .07, .08, 0, .06, .12, head, coll, turn=.4)
    antennae(head, coll, .1, .05, .06, .55, ink, ink)
    for s, side in ((-1, 'L'), (1, 'R')):
        w = node(f'wing-{side}', s * .08, 0, 0, b, coll)
        flat(f'wing-{side}-skin', wm, BWING, 0, 0, 0, w, coll, sx=s, thick=.06)
        blob(f'wing-{side}-spot-a', white, .2, .05, .2, s * 1.35, 0, .9, w, coll, seg=10)
        blob(f'wing-{side}-spot-b', white, .14, .05, .14, s * 1.0, 0, -.75, w, coll, seg=10)
        blob(f'wing-{side}-rim', ink, .28, .045, .16, s * 1.75, 0, .7, w, coll, seg=10)
    fw.swatches([f'var-{v}' for v in BUTTER], root, coll)
    return root


def flutter(root, seconds):
    """Two wing beats a loop (0.8 s), the body bobbing with each."""
    def pose(O, t):
        u = TAU * t / seconds
        f = abs(math.sin(u))
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'wing-{side}'].rotation_quaternion = Q(0, 0, s * (.15 + 1.05 * f))
        O['body'].location = P(0, .15 * (1 - f), 0)
    K.clip('flap', root, seconds, pose)


def snail(coll):
    SB = mat('snail-skin', '#ffe6b8', rough=.4)
    shell = mat('snail-shell', '#c77a3a', rough=.35)
    ring = mat('snail-ring', '#ffd9a0', rough=.35)
    ink = mat('ink', LK, rough=.3)
    root = node('snail', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('foot', SB, .5, .4, 1.8, 0, .4, 0, b, coll, seg=22)
    head = node('head', 0, .85, 1.5, b, coll)
    blob('head-ball', SB, .45, .42, .42, 0, 0, 0, head, coll, seg=18)
    blob('smile', ink, .12, .035, .035, 0, -.14, .4, head, coll, seg=8)
    for s, side in ((-1, 'L'), (1, 'R')):
        st = node(f'stalk-{side}', s * .18, .3, .1, head, coll, rot=(.25, 0, -s * .3))
        pole(f'stalk-{side}-pole', SB, .07, .6, 0, .3, 0, st, coll, seg=8)
        e = node(f'eye-{side}', 0, .68, 0, st, coll)
        blob(f'eye-{side}-white', mat('eye-white', '#ffffff', rough=.25), .15, .15, .15, 0, 0, 0, e, coll, seg=12)
        blob(f'eye-{side}-pupil', ink, .08, .08, .06, 0, 0, .11, e, coll, seg=8)
    sh = node('shell', 0, 1.4, -.25, b, coll)
    blob('shell-ball', shell, .78, 1.1, 1.1, 0, 0, 0, sh, coll, seg=24)
    for s in (-1, 1):  # the spiral, as rings on both sides
        for rho, w in ((.62, .09), (.32, .07)):
            x = .78 * math.sqrt(1 - (rho / 1.1) ** 2)
            torus(f'shell-ring-{s:+d}-{rho}', ring, rho, w, s * x, 0, 0, sh, coll, rot=(0, math.pi / 2, 0), seg=(22, 8))
        blob(f'shell-core-{s:+d}', ring, .06, .14, .14, s * .77, 0, 0, sh, coll, seg=10)
    return root


def creep(root, seconds):
    """Stretches forward and gathers up, eye stalks swaying (2.5 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].scale = (1 - .03 * math.sin(u), 1, 1 + .07 * math.sin(u))
        O['shell'].rotation_quaternion = Q(.05 * math.sin(u - 1), 0, .04 * math.sin(u))
        O['head'].rotation_quaternion = Q(.08 * math.sin(u), .12 * math.sin(u / 1), 0)
        for s, side in ((-1, 'L'), (1, 'R')):
            O[f'stalk-{side}'].rotation_quaternion = Q(.25 + .15 * math.sin(u + s), 0, -s * (.3 + .12 * math.sin(2 * u)))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('creep', root, seconds, pose)


def characters():
    return [
        dict(name='ladybird', build=ladybird, clips=[('walk', walk, 1.71)], origin='feet',
             variants=[f'var-{v}' for v in LADY],
             preview=dict(clip='walk', frame=6, cam=((5, -7, 5), (0, -.2, .7)), ortho=3.4, w=800, h=700)),
        dict(name='bee', build=bee, clips=[('fly', bee_fly, 1.0)], origin='center',
             preview=dict(clip='fly', frame=3, cam=((6, -7, 3), (0, 0, .1)), ortho=3.2, w=800, h=700)),
        dict(name='caterpillar', build=caterpillar, clips=[('crawl', crawl, 1.85)], origin='feet',
             preview=dict(clip='crawl', frame=14, cam=((10, -6, 4), (0, 0, 1)), ortho=9.6, w=1000, h=600)),
        dict(name='butterfly', build=butterfly, clips=[('flap', flutter, .8)], origin='center',
             variants=[f'var-{v}' for v in BUTTER],
             preview=dict(clip='flap', frame=0, cam=((2, -5, 5), (0, 0, .1)), ortho=4.2, w=800, h=700)),
        dict(name='snail', build=snail, clips=[('creep', creep, 2.5)], origin='feet',
             preview=dict(clip='creep', frame=10, cam=((8, -5, 3), (0, -.2, 1.3)), ortho=4.6, w=800, h=700)),
    ]


def poster(roots):
    spots = {'caterpillar': ((-2.5, 4.5, 0), .9, 'crawl', 14), 'snail': ((4.4, 2.5, 0), -.9, 'creep', 10),
             'ladybird': ((.9, -3.6, 0), .35, 'walk', 6), 'bee': ((3.2, -.5, 3.6), -.7, 'fly', 3),
             'butterfly': ((-4.2, 0, 3.4), .4, 'flap', 0)}
    for name, (loc, rz, clipname, fr) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, fr)
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    roots['butterfly'].rotation_euler = (-1.0, 0, math.pi + .4)  # tipped toward the camera so its wings show
    return dict(cam=(0, -15, 3.4), target=(0, 0, 1.9), lens=36, frame=6, light=8.0,
                bg=[(0, '#4fb0ff'), (.42, '#bfe9ff'), (.6, '#f4ffd8'), (.62, '#a8dc7a'), (1, '#63b846')],
                rim=('#fff3c2', '#d8ffd0'))
