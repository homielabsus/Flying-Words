"""Space Ride 3D: the rocket and the UFO (def3D('space3d'), index.html ~7057).

Same parts, sizes and pivots as the code. The rocket's root is the code's
'aim' group and 'ship' keeps its quarter turn, so the nose points along the
travel direction (+Z in the page, -Y here). Planets, rocks and the star
tunnel are scenery and stay in the code."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, pole, spike, torus

TAU = 2 * math.pi


def rocket(coll):
    white = mat('hull', '#f7f9ff', rough=.35)
    red = mat('nose', '#ff4d6d', rough=.38)
    engine = mat('engine', '#59607a', rough=.45, metal=.2)
    fin = mat('fin', '#2fb8ff', rough=.38)
    gold = mat('porthole', '#ffd23f', rough=.35)
    glass = mat('glass', '#7fe0ff', rough=.12, emit='#2a8fb0')
    hot = mat('flame', '#ffb300', rough=.5, emit='#ffb300')
    core = mat('flame-core', '#fff4b0', rough=.5, emit='#fff4b0')
    root = node('rocket', coll=coll)
    ship = node('ship', parent=root, coll=coll, rot=(math.pi / 2, 0, 0))
    pole('body', white, .85, 2.6, 0, 0, 0, ship, coll, seg=24)
    spike('nose', red, .85, 1.5, 0, 2.05, 0, ship, coll, seg=24)
    blob('nose-tip', red, .16, .16, .16, 0, 2.72, 0, ship, coll, seg=10)
    pole('band', red, .88, .35, 0, -.9, 0, ship, coll, seg=24)
    pole('engine', engine, .6, .5, 0, -1.55, 0, ship, coll, seg=20, r2=.85)
    for i in range(3):
        a = i * TAU / 3
        K.block(f'fin-{i}', fin, .14, 1.2, 1.1, math.cos(a) * 1.1, -1.05, math.sin(a) * 1.1, ship, coll,
                rot=(0, -a, 0), bevel=.06)
    for s in (1, -1):
        torus(f'porthole-{s:+d}', gold, .36, .1, 0, .45, s * .86, ship, coll, seg=(20, 8))
        blob(f'glass-{s:+d}', glass, .32, .32, .12, 0, .45, s * .8, ship, coll, seg=14)
    fl = node('flame', 0, -1.8, 0, ship, coll)
    spike('flame-outer', hot, .55, 2.2, 0, -1.05, 0, fl, coll, rot=(math.pi, 0, 0), seg=16)
    spike('flame-inner', core, .3, 1.4, 0, -.65, 0, fl, coll, rot=(math.pi, 0, 0), seg=12)
    return root


def fly(root, seconds):
    """A slow roll and a flickering flame (8 s loop, as the code's .8 rad/s)."""
    def pose(O, t):
        u = t / seconds
        O['ship'].rotation_quaternion = Q(math.pi / 2, 0, 0) @ Q(0, TAU * u, 0)
        f = .85 + .2 * math.sin(TAU * 47 * u) + .1 * math.sin(TAU * 78 * u)
        O['flame'].scale = (1, 1, f)
    K.clip('fly', root, seconds, pose)


def ufo(coll):
    hull = mat('ufo-hull', '#b9c2d8', rough=.3, metal=.25)
    dome = mat('ufo-dome', '#7fffd4', rough=.08, emit='#1f8f73')
    lamp_y = mat('lamp-yellow', '#ffd23f', rough=.3, emit='#ffd23f')
    lamp_p = mat('lamp-pink', '#ff4d9d', rough=.3, emit='#ff4d9d')
    beam = mat('beam', '#9bffe0', rough=.5, emit='#9bffe0')
    root = node('ufo', coll=coll)
    body = node('saucer', parent=root, coll=coll)
    blob('disc', hull, 2.2, .62, 2.2, 0, 0, 0, body, coll, seg=32)
    blob('dome', dome, 1.05, 1.05, 1.05, 0, .45, 0, body, coll, seg=24)
    for i in range(8):
        a = i * math.pi / 4
        blob(f'lamp-{i}', lamp_y if i % 2 else lamp_p, .2, .2, .2, math.cos(a) * 1.85, -.12, math.sin(a) * 1.85,
             body, coll, seg=10)
    blob('beam', beam, .5, .12, .5, 0, -.6, 0, body, coll, seg=16)
    return root


def hover(root, seconds):
    """Spins, wobbles and bobs in place (4 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['saucer'].location = P(0, .35 * math.sin(2 * u), 0)
        O['saucer'].rotation_quaternion = Q(.25 + .1 * math.sin(3 * u), u, .12 * math.sin(u))
    K.clip('hover', root, seconds, pose)


def characters():
    return [
        dict(name='rocket', build=rocket, clips=[('fly', fly, 8.0)], origin='center',
             preview=dict(clip='fly', frame=4, cam=((11, -6, 4), (0, -.3, 0)), ortho=7.5, w=900, h=800)),
        dict(name='ufo', build=ufo, clips=[('hover', hover, 4.0)], origin='center',
             preview=dict(clip='hover', frame=10, cam=((3, -12, 4), (0, 0, 0)), ortho=5.6, w=900, h=700)),
    ]


def poster(roots):
    K.show_clip(roots['rocket'], 'fly', 6)
    K.show_clip(roots['ufo'], 'hover', 6)
    r = roots['rocket']
    r.rotation_mode = 'XYZ'
    r.rotation_euler = (-.8, 0, 1.25)
    r.location = (-3.2, 0, -.4)
    u = roots['ufo']
    u.location = (4.2, 4, 1.6)
    u.rotation_mode = 'XYZ'
    u.rotation_euler = (.22, 0, 0)
    return dict(cam=(0, -24, 1.6), target=(.4, 0, .3), lens=46, frame=6, light=5.5,
                bg=[(0, '#04041a'), (.45, '#3b1268'), (.75, '#1a0b45'), (1, '#05051c')], rim=('#9fd0ff', '#ff9a3d'))
