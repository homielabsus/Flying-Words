"""Block World 3D: the chick, pig, sheep, cow and the boat (def3D('blocks3d'),
index.html ~7223).

Rounded blocks at the code's sizes, in the code's units: the page draws the
pets at scale 1.5 and can keep doing so. Legs pivot at the hip (the code turns
them about their middle), and the body tilt and the hop sit on their own
nodes, so the code's walk carries over. Box eyes get a shine and the pets get
cheeks. The island, trees, flowers and clouds are scenery and stay in the code."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, block

TAU = 2 * math.pi


def face(prefix, head, eye_xy, z, coll, w=.14, h=.16, cheek=None):
    ink = mat('ink', '#1b1b3a', rough=.3)
    shine = mat('eye-white', '#ffffff', rough=.25)
    pink = mat('cheek', '#ff8fb0', rough=.4)
    ex, ey = eye_xy
    for s in (-1, 1):
        e = node(f'{prefix}eye-{"L" if s < 0 else "R"}', s * ex, ey, z, head, coll)
        block(f'{prefix}eye-{s:+d}', ink, w, h, .06, 0, 0, 0, e, coll, bevel=.02)
        block(f'{prefix}shine-{s:+d}', shine, w * .38, h * .34, .02, -w * .18, h * .22, .035, e, coll, bevel=.008)
        if cheek:
            block(f'{prefix}cheek-{s:+d}', pink, w * 1.1, h * .45, .03, s * (ex + cheek * .45), ey - h * 1.15, z, head, coll,
                  bevel=.012)


def chick(coll):
    skin = mat('chick', '#fffbe8', rough=.5)
    beak = mat('beak', '#ffa520', rough=.45)
    comb = mat('comb', '#ff3b3b', rough=.45)
    root = node('chick', coll=coll)
    hop = node('hop', parent=root, coll=coll)
    b = node('body', 0, .41, 0, hop, coll)
    block('torso', skin, .7, .7, .9, 0, .34, 0, b, coll)
    block('wing-L', skin, .1, .4, .55, -.38, .3, -.05, b, coll)
    block('wing-R', skin, .1, .4, .55, .38, .3, -.05, b, coll)
    head = node('head', 0, .89, .4, b, coll)
    block('head-box', skin, .5, .55, .5, 0, 0, 0, head, coll)
    block('beak-box', beak, .2, .15, .25, 0, -.05, .35, head, coll, bevel=.04)
    block('comb-box', comb, .14, .22, .3, 0, .38, 0, head, coll, bevel=.04)
    face('', head, (.16, .1), .25, coll, w=.08, h=.1, cheek=.1)
    for s in (-1, 1):
        leg = node(f'leg-{"L" if s < 0 else "R"}', s * .2, .41, 0, hop, coll)
        block(f'leg-box-{s:+d}', beak, .12, .42, .12, 0, -.21, 0, leg, coll, bevel=.03)
        block(f'foot-box-{s:+d}', beak, .2, .06, .26, 0, -.4, .06, leg, coll, bevel=.02)
    return root


def quad(coll, name, skin, head_m, leg_m, extra):
    root = node(name, coll=coll)
    hop = node('hop', parent=root, coll=coll)
    b = node('body', 0, .62, 0, hop, coll)
    block('torso', skin, 1.2, 1, 1.7, 0, .43, 0, b, coll, bevel=.2)
    head = node('head', 0, .83, 1.15, b, coll)
    block('head-box', head_m, 1, .95, .9, 0, 0, 0, head, coll, bevel=.2)
    face('', head, (.3, .13), .46, coll, cheek=.14)
    for i, (x, z) in enumerate(((-.38, .55), (.38, .55), (-.38, -.6), (.38, -.6))):
        leg = node(f'leg-{i}', x, .62, z, hop, coll)
        block(f'leg-box-{i}', leg_m, .34, .62, .34, 0, -.31, 0, leg, coll, bevel=.08)
    extra(b, head)
    return root


def pig(coll):
    skin = mat('pig', '#ffa0c0', rough=.5)
    snout = mat('pig-snout', '#ff7fa8', rough=.45)
    ink = mat('ink', '#1b1b3a', rough=.3)

    def extra(b, head):
        block('snout', snout, .5, .35, .2, 0, -.13, .53, head, coll, bevel=.08)
        for s in (-1, 1):
            block(f'nostril-{s:+d}', ink, .08, .1, .03, s * .1, -.13, .64, head, coll, bevel=.015)
            block(f'ear-{s:+d}', snout, .26, .24, .2, s * .36, .55, -.05, head, coll, bevel=.06)
        block('tail', snout, .12, .12, .2, 0, .7, -.92, b, coll, bevel=.04)
    return quad(coll, 'pig', skin, skin, skin, extra)


def sheep(coll):
    wool = mat('wool', '#f8f8f8', rough=.7)
    dark = mat('sheep-face', '#4a3f4a', rough=.55)

    def extra(b, head):
        block('fleece', wool, 1.36, 1.14, 1.5, 0, .5, -.1, b, coll, bevel=.3)
        block('fringe', wool, .9, .3, .5, 0, .5, .05, head, coll, bevel=.12)
        for s in (-1, 1):
            block(f'ear-{s:+d}', dark, .3, .14, .2, s * .58, .22, -.05, head, coll, bevel=.05)
    return quad(coll, 'sheep', wool, dark, dark, extra)


def cow(coll):
    hide = mat('cow', '#ffffff', rough=.5)
    spot = mat('cow-spot', '#33303a', rough=.5)
    nose = mat('cow-snout', '#ffb3c7', rough=.45)
    horn = mat('horn', '#f2e6c8', rough=.45)
    ink = mat('ink', '#1b1b3a', rough=.3)

    def extra(b, head):
        for i, (x, z, w, d) in enumerate(((.3, -.2, .62, .5), (-.35, .45, .5, .5), (0, -.6, .7, .4))):
            block(f'spot-{i}', spot, w, .08, d, x, .94, z, b, coll, bevel=.03)
        block('spot-side', spot, .06, .45, .55, .6, .45, -.3, b, coll, bevel=.02)
        block('snout', nose, .62, .3, .2, 0, -.27, .52, head, coll, bevel=.08)
        for s in (-1, 1):
            block(f'nostril-{s:+d}', ink, .08, .08, .03, s * .14, -.27, .63, head, coll, bevel=.015)
            block(f'horn-{s:+d}', horn, .14, .3, .14, s * .44, .55, -.05, head, coll, bevel=.05)
            block(f'ear-{s:+d}', spot, .26, .14, .16, s * .6, .28, -.05, head, coll, bevel=.05)
    return quad(coll, 'cow', hide, hide, hide, extra)


def walk(hops, legs4):
    """The code's walk as a 1.5 s loop: hops, a nodding body and swinging legs."""
    def make(root, seconds):
        def pose(O, t):
            u = TAU * t / seconds
            O['hop'].location = P(0, abs(math.sin(hops * u / 2)) * (.35 if hops > 2 else .22), 0)
            O['body'].rotation_quaternion = Q(.06 * math.sin(u), 0, 0)
            if legs4:
                for i in range(4):
                    ph = (math.pi if i % 2 else 0) + (math.pi if i > 1 else 0)
                    O[f'leg-{i}'].rotation_quaternion = Q(.5 * math.sin(2 * u + ph), 0, 0)
            else:
                for i, side in enumerate(('L', 'R')):
                    O[f'leg-{side}'].rotation_quaternion = Q(.5 * math.sin(2 * u + i * math.pi), 0, 0)
            k = K.blink(t, seconds)
            for side in ('L', 'R'):
                O[f'eye-{side}'].scale = (1, 1, k)
        K.clip('walk', root, seconds, pose)
    return make


def boat(coll):
    wood = mat('hull', '#b5651d', rough=.55)
    mast_m = mat('mast', '#6b3f17', rough=.55)
    sail = mat('sail', '#ffffff', rough=.5)
    flag = mat('flag', '#ff4d6d', rough=.45)
    root = node('boat', coll=coll)
    b = node('hull-pivot', parent=root, coll=coll)
    block('hull', wood, 1.4, .6, 3, 0, .1, 0, b, coll, bevel=.18)
    block('deck', mast_m, 1.1, .1, 2.6, 0, .38, 0, b, coll, bevel=.04)
    block('mast', mast_m, .14, 2.6, .14, 0, 1.5, 0, b, coll, bevel=.04)
    block('sail', sail, .08, 1.6, 1.7, 0, 1.7, -.1, b, coll, bevel=.03)
    block('flag', flag, .1, .4, .6, 0, 2.9, -.3, b, coll, bevel=.03)
    return root


def bob(root, seconds):
    """Bobs and rocks on the waves (3 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['hull-pivot'].location = P(0, .12 * math.sin(u), 0)
        O['hull-pivot'].rotation_quaternion = Q(.05 * math.sin(u + 1), 0, .06 * math.sin(2 * u))
    K.clip('bob', root, seconds, pose)


def characters():
    pv = lambda h: dict(clip='walk', frame=8, cam=((4.2, -7.5, 2.6 * h), (0, 0, .95 * h)), ortho=3.3 * h, w=800, h=800)
    return [
        dict(name='chick', build=chick, clips=[('walk', walk(3, False), 1.5)], origin='feet', preview=pv(.92)),
        dict(name='pig', build=pig, clips=[('walk', walk(2, True), 1.5)], origin='feet', preview=pv(1)),
        dict(name='sheep', build=sheep, clips=[('walk', walk(2, True), 1.5)], origin='feet', preview=pv(1)),
        dict(name='cow', build=cow, clips=[('walk', walk(2, True), 1.5)], origin='feet', preview=pv(1.05)),
        dict(name='boat', build=boat, clips=[('bob', bob, 3.0)], origin='waterline',
             preview=dict(clip='bob', frame=10, cam=((6, -7, 3), (0, 0, 1.4)), ortho=4.2, w=800, h=900)),
    ]


def poster(roots):
    spots = {'cow': (-3.6, 1.2, -.5), 'sheep': (-1.3, -.4, -.25), 'pig': (1.3, -.4, .25), 'chick': (3.2, -1.2, .45)}
    for o in [roots['boat']] + list(roots['boat'].children_recursive):  # no water in the poster
        o.hide_render = True
    for name, (x, y, r) in spots.items():
        o = roots[name]
        K.show_clip(o, 'walk', 8)
        o.location = (x, y, 0)
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, r)
    return dict(cam=(0, -13, 4.2), target=(0.4, 0, 1.0), lens=40, frame=8, light=5.0,
                bg=[(0, '#2f8cf0'), (.5, '#7cc8ff'), (.6, '#d8f3ff'), (.62, '#62c94f'), (1, '#3f9a3a')],
                rim=('#ffffff', '#fff3d0'))
