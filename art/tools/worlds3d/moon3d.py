"""Moon Buddies 3D: the astronaut, alien, rover and UFO (def3D('moon3d'),
index.html ~7854).

Same parts, sizes, colours and pivots as the code. The code's aliens are
one-eyed or two-eyed: the alien GLB has both looks as nodes named eyes-one
and eyes-two, for the page to show one. The astronaut's clip includes its
hop and the alien's includes rising out of the ground, as in the code.
The lander, flag, craters, rocks and Earth are scenery."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, pole, eyes

TAU = 2 * math.pi


def ease(x):
    return x * x * (3 - 2 * x)


def astronaut(coll):
    AW = mat('suit', '#f4f6fb', rough=.45)
    AG = mat('suit-grey', '#9aa3b8', rough=.45)
    visor = mat('visor', '#ffc23a', rough=.08, metal=.6)
    red = mat('suit-red', '#ff4d6d', rough=.4)
    steel = mat('steel', '#7f879c', rough=.35, metal=.3)
    root = node('astronaut', coll=coll)
    ab = node('body', parent=root, coll=coll)
    blob('torso', AW, .62, .72, .5, 0, 1.75, 0, ab, coll, seg=24)
    block('backpack', AG, .9, 1.05, .42, 0, 1.9, -.55, ab, coll, bevel=.14)
    block('chest-panel', AG, .5, .34, .1, 0, 1.8, .46, ab, coll, bevel=.04)
    for k, c in enumerate(('#ff4d6d', '#ffd23f', '#4cd964')):
        blob(f'chest-light-{k}', mat(f'light-{k}', c, rough=.3, emit=c), .06, .06, .04, (k - 1) * .14, 1.8, .52, ab, coll,
             seg=8)
    helm = node('helmet', 0, 2.85, 0, ab, coll)
    blob('helmet-shell', AW, .62, .6, .62, 0, 0, 0, helm, coll, seg=24)
    blob('visor-glass', visor, .48, .4, .32, 0, .02, .36, helm, coll)
    pole('antenna', steel, .03, .5, .35, .7, -.1, helm, coll, seg=6)
    blob('antenna-tip', mat('beacon', '#ff4d6d', rough=.3, emit='#ff4d6d'), .08, .08, .08, .35, .98, -.1, helm, coll,
         seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        a = node(f'arm-{side}', s * .72, 2.2, 0, ab, coll)
        blob(f'arm-{side}-sleeve', AW, .22, .5, .22, 0, -.4, 0, a, coll, seg=14)
        blob(f'arm-{side}-band', red, .24, .08, .24, 0, -.3, 0, a, coll, seg=14)
        blob(f'glove-{side}', AG, .2, .2, .2, 0, -.9, 0, a, coll, seg=12)
        g = node(f'leg-{side}', s * .3, 1.15, 0, ab, coll)
        blob(f'leg-{side}-thigh', AW, .26, .55, .28, 0, -.45, 0, g, coll, seg=14)
        block(f'boot-{side}', AG, .36, .3, .62, 0, -1, .1, g, coll, bevel=.1)
    return root


def hop(root, seconds):
    """The code's moon hop (1.8 s loop): up, float, land with a squash."""
    def pose(O, t):
        h = (t / seconds) % 1
        air = 4 * h * (1 - h)
        land = max(0, 1 - min(h, 1 - h) * 9)
        O['body'].location = P(0, 2 * air, 0)
        O['body'].scale = (1 + .1 * land, 1 + .1 * land, 1 - .14 * land)
        O['body'].rotation_quaternion = Q(.12 + .1 * air, 0, 0)
        O['helmet'].rotation_quaternion = Q(0, .3 * math.sin(TAU * t / seconds), 0)
        for i, (s, side) in enumerate(((-1, 'L'), (1, 'R'))):
            O[f'arm-{side}'].rotation_quaternion = Q(-.3 * air, 0, s * (.3 + 1.5 * air))
            O[f'leg-{side}'].rotation_quaternion = Q((1 if i else -1) * .45 * air - .2 * air, 0, 0)
    K.clip('hop', root, seconds, pose)


def alien(coll):
    lime = mat('alien', '#7dff6a', rough=.4)
    lime2 = mat('alien-dark', '#4fd95a', rough=.4)
    pink = mat('alien-pink', '#ff7ad9', rough=.4)
    mouth = mat('alien-mouth', '#2a7a3a', rough=.4)
    root = node('alien', coll=coll)
    b = node('body', parent=root, coll=coll)
    blob('torso', lime, .55, .7, .5, 0, .7, 0, b, coll, seg=24)
    blob('belly', lime2, .4, .3, .3, 0, .35, .25, b, coll, seg=16)
    blob('mouth', mouth, .16, .05, .05, 0, .55, .5, b, coll, seg=10)
    for s, side in ((-1, 'L'), (1, 'R')):
        pole(f'antenna-{side}', lime2, .03, .5, s * .22, 1.55, 0, b, coll, rot=(0, 0, -s * .3), seg=6)
        blob(f'antenna-tip-{side}', pink, .09, .09, .09, s * .3, 1.82, 0, b, coll, seg=10)
        a = node(f'arm-{side}', s * .5, .85, 0, b, coll)
        blob(f'arm-{side}-ball', lime2, .1, .34, .1, s * .12, .25, 0, a, coll, seg=10)
    one = node('eyes-one', parent=b, coll=coll)
    e = node('eye-C', 0, 1, .28, one, coll)
    white = mat('eye-white', '#ffffff', rough=.25)
    ink = mat('ink', '#1b1b3a', rough=.3)
    blob('eye-C-white', white, .34, .34, .34, 0, 0, 0, e, coll, seg=20)
    blob('eye-C-pupil', ink, .18, .18, .14, 0, .02, .24, e, coll, seg=14)
    blob('eye-C-shine', white, .05, .05, .04, .07, .1, .35, e, coll, seg=8)
    two = node('eyes-two', parent=b, coll=coll)
    eyes('', .2, .24, 0, 1, .34, two, coll)
    return root


def pop(root, seconds):
    """Rises out of the ground, waves both arms, sinks back (7 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        up = ease(min(1, max(0, math.sin(u) * 1.4 + .55)))
        O['body'].location = P(0, -1.9 + 1.9 * up, 0)
        O['body'].rotation_quaternion = Q(0, .6 * math.sin(u), .1 * math.sin(3 * u))
        for i, (s, side) in enumerate(((-1, 'L'), (1, 'R'))):
            O[f'arm-{side}'].rotation_quaternion = Q(0, 0, -s * (.4 + .9 * up + .4 * math.sin(8 * u)))
        b = K.blink(t, seconds, .35)
        for n in ('eye-C', 'eye-L', 'eye-R'):
            O[n].scale = (1, 1, b)
    K.clip('pop', root, seconds, pose)


def rover(coll):
    grey = mat('rover-grey', '#c9d2e6', rough=.4)
    gold = mat('rover-gold', '#e8b84a', rough=.3, metal=.5)
    steel = mat('steel', '#7f879c', rough=.35, metal=.3)
    tyre = mat('tyre', '#3b4058', rough=.6)
    hub = mat('hub', '#ffd23f', rough=.4)
    solar = mat('solar', '#2f6bff', rough=.2, metal=.2)
    red = mat('beacon', '#ff4d6d', rough=.3, emit='#ff4d6d')
    root = node('rover', coll=coll)
    rv = node('body', parent=root, coll=coll)
    block('chassis', grey, 2.3, .55, 3.4, 0, 1.2, 0, rv, coll, bevel=.18)
    block('cabin', gold, 1.6, .5, 1.4, 0, 1.75, -.6, rv, coll, bevel=.15)
    for i, (x, z) in enumerate((x, z) for x in (-1.4, 1.4) for z in (-1.3, 0, 1.3)):
        w = node(f'wheel-{i}', x, .6, z, root, coll)
        pole(f'tyre-{i}', tyre, .6, .45, 0, 0, 0, w, coll, rot=(0, 0, math.pi / 2), seg=20)
        block(f'hub-a-{i}', hub, .5, .16, .9, 0, 0, 0, w, coll, bevel=.05)
        block(f'hub-b-{i}', hub, .5, .9, .16, 0, 0, 0, w, coll, bevel=.05)
    mast = node('mast', 0, 1.5, 1.2, rv, coll)
    pole('mast-pole', steel, .09, 1.5, 0, .75, 0, mast, coll, seg=10)
    head = node('head', 0, 1.7, 0, mast, coll)
    block('head-box', grey, 1.1, .6, .6, 0, 0, 0, head, coll, bevel=.2)
    eyes('', .2, .28, 0, 0, .32, head, coll)
    block('solar', solar, 2.6, .08, 1.5, 0, 2.2, -1.3, rv, coll, rot=(-.3, 0, 0), bevel=.03)
    dish = node('dish', .8, 2, -.2, rv, coll)
    pole('dish-pole', steel, .04, .8, 0, .4, 0, dish, coll, seg=6)
    blob('dish-light', red, .1, .1, .1, 0, .85, 0, dish, coll, seg=10)
    return root


def drive(root, seconds):
    """Wheels roll, the body jiggles, the head looks around (3 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        for i in range(6):
            O[f'wheel-{i}'].rotation_quaternion = Q(u, 0, 0)
        O['body'].location = P(0, .04 * math.sin(4 * u), 0)
        O['body'].rotation_quaternion = Q(0, 0, .015 * math.sin(3 * u))
        O['head'].rotation_quaternion = Q(.15 * math.sin(2 * u), .9 * math.sin(u), 0)
        O['dish'].rotation_quaternion = Q(0, 2 * u, 0)
        b = K.blink(t, seconds, .7)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('drive', root, seconds, pose)


def ufo(coll):
    grey = mat('ufo-grey', '#c9d2e6', rough=.3, metal=.25)
    dome = mat('ufo-dome', '#9fe9ff', rough=.08)
    lime = mat('alien', '#7dff6a', rough=.4)
    root = node('ufo', coll=coll)
    sc = node('saucer', parent=root, coll=coll)
    blob('disc', grey, 1.4, .3, 1.4, 0, 0, 0, sc, coll, seg=28)
    blob('pilot', lime, .34, .4, .32, 0, .42, 0, sc, coll, seg=16)
    eyes('', .12, .15, 0, .58, .24, sc, coll)
    blob('dome', dome, .78, .7, .78, 0, .3, 0, sc, coll, seg=24)
    for i in range(8):
        a = i * TAU / 8
        c = '#ffd23f' if i % 2 else '#ff4d9d'
        blob(f'lamp-{i}', mat(f'lamp-{i % 2}', c, rough=.3, emit=c), .13, .13, .13, 1.2 * math.cos(a), -.1, 1.2 * math.sin(a),
             sc, coll, seg=10)
    return root


def hover(root, seconds):
    """Bobs and wobbles in place, the pilot blinking (4 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['saucer'].location = P(0, .6 * math.sin(u), 0)
        O['saucer'].rotation_quaternion = Q(.15 * math.sin(2 * u), 0, .16 * math.cos(u))
        b = K.blink(t, seconds)
        O['eye-L'].scale = O['eye-R'].scale = (1, 1, b)
    K.clip('hover', root, seconds, pose)


def characters():
    return [
        dict(name='astronaut', build=astronaut, clips=[('hop', hop, 1.8)], origin='feet',
             preview=dict(clip='hop', frame=27, cam=((3, -9, 3), (0, 0, 2.1)), ortho=4.4, w=700, h=900)),
        dict(name='alien', build=alien, clips=[('pop', pop, 7.0)], origin='feet',
             preview=dict(clip='pop', frame=50, cam=((2, -7, 2), (0, 0, 1)), ortho=2.9, w=700, h=800, hide=['eyes-one'])),
        dict(name='rover', build=rover, clips=[('drive', drive, 3.0)], origin='feet',
             preview=dict(clip='drive', frame=10, cam=((7, -8, 4), (0, -.3, 1.8)), ortho=6, w=800, h=800)),
        dict(name='ufo', build=ufo, clips=[('hover', hover, 4.0)], origin='center',
             preview=dict(clip='hover', frame=0, cam=((2, -8, 2.5), (0, 0, .2)), ortho=3.6, w=800, h=600)),
    ]


def poster(roots):
    import bpy
    for o in [bpy.data.objects['eyes-two']] + list(bpy.data.objects['eyes-two'].children_recursive):
        o.hide_render = True  # the poster's alien is the one-eyed kind
    spots = {'rover': ((-4.6, 3, 0), .55, 'drive', ), 'astronaut': ((0, -1, 0), -.2, 'hop'),
             'alien': ((3.6, -1.6, 0), -.5, 'pop'), 'ufo': ((4.6, 4, 5.6), -.3, 'hover')}
    for name, (loc, rz, clipname) in spots.items():
        o = roots[name]
        K.show_clip(o, clipname, {'hop': 27, 'pop': 50}.get(clipname, 10))
        o.location = loc
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, rz)
    return dict(cam=(0, -17, 3.4), target=(0, 0, 2.2), lens=36, frame=10, light=7.0,
                bg=[(0, '#00000a'), (.45, '#0b0b26'), (.66, '#2a2a4a'), (.68, '#9a9eae'), (1, '#b4b8c6')],
                rim=('#cfe4ff', '#ffe9c2'))
