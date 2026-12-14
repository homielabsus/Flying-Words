"""Neon Sunset 3D: the car (def3D('neon3d'), index.html ~7143).

The code's car drives away from the camera (its tail lights are at +z). Like
every GLB here it is built facing +Z (Blender -Y), so the code's sizes are
mirrored front to back and the page turns it half a turn. The code's glowing
edge lines become emissive trim strips; headlights are added for the poster.
Palms, gates and the road are scenery and stay in the code."""
import math
from worlds3d import kit3d as K
from worlds3d.kit3d import P, Q, node, mat, blob, block, pole

TAU = 2 * math.pi


def car(coll):
    paint = mat('car-body', '#2a1158', rough=.3, metal=.1)
    roof = mat('car-cabin', '#3a1a78', rough=.3, metal=.1)
    glass = mat('car-glass', '#5fc8e0', rough=.08)
    cyan = mat('neon-cyan', '#4dfcff', rough=.3, emit='#4dfcff')
    pink = mat('neon-pink', '#ff6be0', rough=.3, emit='#ff6be0')
    tail = mat('tail-light', '#ff2d5e', rough=.3, emit='#ff2d5e')
    head = mat('head-light', '#fff36b', rough=.3, emit='#fff36b')
    tyre = mat('tyre', '#1a1030', rough=.6)
    root = node('car', coll=coll)
    body = node('body', parent=root, coll=coll)
    block('chassis', paint, 3.4, .8, 6, 0, .9, 0, body, coll, bevel=.22)
    block('cabin', roof, 2.7, .75, 2.8, 0, 1.62, -.1, body, coll, bevel=.25)
    block('windshield', glass, 2.3, .5, .08, 0, 1.66, 1.32, body, coll, rot=(-.35, 0, 0), bevel=.03)
    block('rear-window', glass, 2.3, .5, .08, 0, 1.66, -1.52, body, coll, rot=(.3, 0, 0), bevel=.03)
    for s in (1, -1):
        block(f'side-window-{s:+d}', glass, .08, .45, 2.2, s * 1.36, 1.66, -.1, body, coll, bevel=.03)
        block(f'trim-{s:+d}', cyan, .09, .09, 5.9, s * 1.72, 1.08, 0, body, coll, bevel=.04)
        block(f'roof-trim-{s:+d}', pink, .08, .08, 2.7, s * 1.36, 2.0, -.1, body, coll, bevel=.035)
        block(f'tail-{s:+d}', tail, .75, .3, .1, s * 1.25, 1, -3.02, body, coll, bevel=.05)
        blob(f'headlight-{s:+d}', head, .32, .2, .08, s * 1.15, 1.0, 3.02, body, coll, seg=14)
    block('tail-bar', tail, 2.9, .1, .1, 0, .68, -3.02, body, coll, bevel=.04)
    block('front-trim', cyan, 3.3, .09, .09, 0, .55, 3.0, body, coll, bevel=.04)
    glow = mat('underglow', '#1f9fae', rough=.5, emit='#127d88')
    blob('underglow', glow, 1.7, .02, 2.9, 0, .12, 0, body, coll, seg=20)
    for i, (x, z) in enumerate(((1.6, 1.9), (-1.6, 1.9), (1.6, -1.9), (-1.6, -1.9))):
        w = node(f'wheel-{i}', x, .62, z, root, coll)
        pole(f'tyre-{i}', tyre, .62, .5, 0, 0, 0, w, coll, rot=(0, 0, math.pi / 2), seg=20)
        pole(f'hub-{i}', cyan, .26, .52, 0, 0, 0, w, coll, rot=(0, 0, math.pi / 2), seg=12)
        block(f'spoke-{i}', paint, .56, .08, .4, 0, 0, 0, w, coll, bevel=.03)
    return root


def cruise(root, seconds):
    """Wheels roll, the body hums and leans a little (2 s loop)."""
    def pose(O, t):
        u = TAU * t / seconds
        O['body'].location = P(0, .04 * math.sin(14 * u), 0)
        O['body'].rotation_quaternion = Q(0, .03 * math.sin(u), .03 * math.cos(u))
        for i in range(4):
            O[f'wheel-{i}'].rotation_quaternion = Q(-4 * u, 0, 0)
    K.clip('cruise', root, seconds, pose)


def characters():
    return [dict(name='car', build=car, clips=[('cruise', cruise, 2.0)], origin='ground',
                 preview=dict(clip='cruise', frame=5, cam=((8, -10, 5), (0, 0, 1.1)), ortho=7.6, w=900, h=700,
                              rim=('#4dfcff', '#ff6be0')))]


def poster(roots):
    K.show_clip(roots['car'], 'cruise', 5)
    c = roots['car']
    c.rotation_mode = 'XYZ'
    c.rotation_euler = (0, 0, math.radians(-35))
    return dict(cam=(4.5, -12, 3.6), target=(0, 0, 1.1), lens=40, frame=5, light=5.0,
                bg=[(0, '#07021c'), (.4, '#5a0f6e'), (.62, '#ff4f9a'), (.64, '#12042c'), (1, '#12042c')],
                rim=('#4dfcff', '#ff6be0'))
