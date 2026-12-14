"""Robot Disco 3D: the robot (three colour variants) and its dance.

Built like def3D('robots3d') in index.html (line ~7328), with the same pivots,
so the code's sizes and poses carry over: feet at 0, hips and torso pivot at
1.55, head 2.35 above the torso pivot, head top 4.4, antenna bulb top 5.24.
Code (x, y, z) is Blender (x, -z, y): Blender faces -Y, Z up."""
import math
import bpy
import fw
from fw import empty, rbox, cyl, sphere, tube_curve, glb_material

WORLD = 'robots3d'
FPS = 30

VARIANTS = {  # skin, trim (from the code)
    'teal': ('#23c9b6', '#ffd23f'),
    'orange': ('#ff7a3d', '#4dfcff'),
    'pink': ('#ff5fa8', '#b6f36b'),
}


def robot(coll):
    for v, (skin, trim) in VARIANTS.items():
        glb_material(f'var-{v}', skin, rough=.4)
        glb_material(f'var-{v}-trim', trim, rough=.4)
    skin, trim = bpy.data.materials['var-teal'], bpy.data.materials['var-teal-trim']
    steel = glb_material('steel', '#c9d2e6', rough=.32, metal=.15)
    screen = glb_material('screen', '#1b1f45', rough=.25)
    eye = glb_material('eye', '#7ffcff', rough=.2, emit='#7ffcff')
    shine = glb_material('shine', '#ffffff', rough=.2, emit='#ffffff')
    cheek = glb_material('cheek', '#ff8fc8', rough=.3, emit='#ff6fb5')
    led = glb_material('led', '#fff36b', rough=.2, emit='#fff36b')
    bulb = glb_material('bulb', '#ff4d6d', rough=.2, emit='#ff4d6d')
    dial = glb_material('dial', '#ffd23f', rough=.3, emit='#c99a10')

    root = empty('robot', coll=coll)
    bounce = empty('bounce', parent=root, coll=coll)
    # legs
    for s, side in ((1, 'L'), (-1, 'R')):
        leg = empty(f'leg-{side}', (s * .42, 0, 1.55), bounce, coll)
        rbox(f'thigh-{side}', (.44, .44, 1.3), (0, 0, -.62), .16, steel, leg, coll)
        rbox(f'foot-{side}', (.62, .95, .32), (0, -.16, -1.39), .15, trim, leg, coll)
    # torso
    torso = empty('torso', (0, 0, 1.55), bounce, coll)
    rbox('torso-shell', (1.6, 1.05, 1.5), (0, 0, .8), .3, skin, torso, coll)
    rbox('belt', (1.12, 1.1, .34), (0, 0, .05), .15, trim, torso, coll)
    rbox('chest', (1.0, .1, .62), (0, -.51, .95), .1, screen, torso, coll)
    for i in range(3):
        sphere(f'led-{i + 1}', ((i - 1) * .28, -.56, 1.02), (.085, .05, .085), led, torso, coll, 16)
    cyl('dial', .15, .1, (0, -.54, .5), dial, torso, coll, rot=(math.pi / 2, 0, 0), bevel=.03)
    cyl('neck', .2, .34, (0, 0, 1.68), steel, torso, coll, bevel=.04)
    # head
    head = empty('head', (0, 0, 2.35), torso, coll)
    rbox('head-shell', (1.34, 1.0, 1.0), (0, 0, 0), .32, skin, head, coll)
    rbox('face', (1.06, .1, .6), (0, -.47, .06), .2, screen, head, coll)
    for s, side in ((1, 'L'), (-1, 'R')):
        e = empty(f'eye-{side}', (s * .25, -.53, .12), head, coll)
        sphere(f'eye-{side}-glow', (0, 0, 0), (.14, .05, .15), eye, e, coll, 24)
        sphere(f'eye-{side}-shine', (.045, -.04, .05), (.04, .02, .04), shine, e, coll, 12)
        sphere(f'cheek-{side}', (s * .4, -.525, -.08), (.07, .03, .045), cheek, head, coll, 12)
        cyl(f'ear-{side}', .21, .22, (s * .74, 0, 0), trim, head, coll, rot=(0, math.pi / 2, 0), bevel=.05)
    tube_curve('mouth', [(-.15, 0, 0), (0, 0, -.09), (.15, 0, 0)], .03, shine, head, coll, loc=(0, -.535, -.1))
    ant = empty('antenna', (0, 0, .5), head, coll)
    cyl('antenna-stalk', .045, .6, (0, 0, .3), steel, ant, coll, seg=12)
    sphere('antenna-bulb', (0, 0, .68), .16, bulb, ant, coll, 20)
    # arms
    for s, side in ((1, 'L'), (-1, 'R')):
        a = empty(f'arm-{side}', (s * 1.02, 0, 1.38), torso, coll)
        sphere(f'shoulder-{side}', (0, 0, 0), .27, steel, a, coll)
        rbox(f'upper-{side}', (.36, .36, .9), (0, 0, -.55), .15, skin, a, coll)
        f = empty(f'forearm-{side}', (0, 0, -1.02), a, coll)
        sphere(f'elbow-{side}', (0, 0, 0), .2, steel, f, coll, 20)
        rbox(f'lower-{side}', (.32, .32, .76), (0, 0, -.45), .14, trim, f, coll)
        sphere(f'hand-{side}', (0, 0, -.93), .23, steel, f, coll)
    fw.swatches([f'var-{v}' for v in VARIANTS] + [f'var-{v}-trim' for v in VARIANTS], torso, coll, (0, 0, .8))
    return root


def ease(x):
    return x * x * (3 - 2 * x)


# the code's arm pose table: [left out, left bend, right out, right bend]
POSE_A = (2.6, .2, .5, 1.6)
POSE_B = (.5, 1.6, 2.6, .2)


def dance(root, seconds=2.0):
    """The code's dance, as a 2 s loop (4 beats at 2 beats a second): a hop on
    every beat, sway, head bob, two arm poses, alternating kicks, a blink.
    In place: the root never moves; the hop is on 'bounce'."""
    O = {o.name.split('.')[0]: o for o in root.children_recursive}  # copies carry .001 suffixes
    act = bpy.data.actions.new('dance')
    n = int(seconds * FPS)
    for o in O.values():
        if o.type == 'EMPTY' and o.name not in ('variants',):
            o.animation_data_create()
            o.animation_data.action = act
    for fr in range(n + 1):
        t = fr / FPS
        B = 2 * t
        k = int(B // 2) % 2
        g = min(1.0, ((B / 2) % 1) * 3.2)
        e = ease(g)
        p0, p1 = (POSE_B, POSE_A) if k == 0 else (POSE_A, POSE_B)
        mix = [p0[i] + (p1[i] - p0[i]) * e for i in range(4)]
        b = O['bounce']
        b.location = (0, 0, .32 * abs(math.sin(math.pi * B)))
        b.rotation_euler = (0, 0, .35 * math.sin(math.pi * B / 2))
        O['torso'].rotation_euler = (.05 * math.sin(2 * math.pi * B), -.12 * math.sin(math.pi * B), 0)
        O['head'].rotation_euler = (0, -.16 * math.sin(math.pi * B), .5 * math.sin(math.pi * B / 2))
        for s, side in ((1, 'L'), (-1, 'R')):
            kk = 0 if s < 0 else 2
            O[f'arm-{side}'].rotation_euler = (.25 * math.sin(math.pi * B + s), -s * mix[kk], 0)
            O[f'forearm-{side}'].rotation_euler = (0, -s * mix[kk + 1], 0)
        for i, side in enumerate(('L', 'R')):
            O[f'leg-{side}'].rotation_euler = (-.55 * max(0.0, math.sin(math.pi * B + i * math.pi)), 0, 0)
        blink = 1.0
        if 49 <= fr <= 55:
            blink = 1 - .88 * math.sin(math.pi * (fr - 49) / 6)
        for side in ('L', 'R'):
            O[f'eye-{side}'].scale = (1, 1, blink)
        for o in O.values():
            if o.animation_data and o.animation_data.action is act:
                o.keyframe_insert('location', frame=fr)
                o.keyframe_insert('rotation_euler', frame=fr)
                o.keyframe_insert('scale', frame=fr)
    return act


def poster(roots):
    """Three robots, one per colour, mid-dance under the disco lights."""
    main = roots['robot']
    for i, v in enumerate(('orange', 'pink')):
        r = robot(main.users_collection[0])
        dance(r)
        for o in r.children_recursive:
            for slot in getattr(o, 'material_slots', []):
                if slot.material and slot.material.name.startswith('var-teal'):
                    slot.material = bpy.data.materials[slot.material.name.replace('teal', v)]
        r.location = (-3.3 if i == 0 else 3.3, .6, 0)
        r.rotation_euler = (0, 0, .25 if i == 0 else -.25)
    return dict(cam=(0, -17, 4.2), target=(0, 0, 2.5), lens=42, frame=8, light=5.0,
                bg=[(0, '#2a0f5c'), (.6, '#5a1f8f'), (1, '#c43f9f')], rim=('#7ffcff', '#ff7ad9'))


def characters():
    return [dict(name='robot', build=robot, clips=[('dance', dance, 2.0)], origin='feet',
                 variants=[f'var-{v}' for v in VARIANTS], hero=True,
                 preview=dict(frame=8, cam=((3.4, -12.5, 3.9), (0, 0, 2.85)), ortho=7.0))]
