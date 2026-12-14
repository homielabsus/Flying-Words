"""Shared parts for the 3D worlds, in the page's own units and axes.

The page builds its characters from a few kit3D shapes (index.html ~6992):
blob (a squashed ball), block (a box), spike (a cone), pole (a cylinder),
eyes, torus and flat shapes. These helpers take the same arguments, in the
page's coordinates (x right, y up, +z towards the camera), and place the part
in Blender (x, -z, y), so a character faces -Y with Z up, as the brief asks.
Rotations are given as the page's Euler XYZ angles too.

clip() turns a pose function pose(O, t) into one looping action: it samples
every frame and keys only the nodes that move."""
import math
import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector
import fw
from fw import glb_material

FPS = 30
SEG = 20  # sphere segments: soft enough at the page's sizes, light in the GLB


def P(x, y, z):
    return (x, -z, y)


def Q(rx=0.0, ry=0.0, rz=0.0):
    """The page's Euler XYZ (R = Rx Ry Rz) as a Blender quaternion."""
    return (Quaternion((1, 0, 0), rx) @ Quaternion((0, 0, 1), ry) @ Quaternion((0, -1, 0), rz))


def node(name, x=0, y=0, z=0, parent=None, coll=None, rot=None):
    o = fw.empty(name, P(x, y, z), parent, coll)
    o.rotation_mode = 'QUATERNION'
    if rot:
        o.rotation_quaternion = Q(*rot)
    return o


def _set(o, rot):
    o.rotation_mode = 'QUATERNION'
    if rot:
        o.rotation_quaternion = Q(*rot)
    return o


def mat(name, color, rough=.42, metal=0.0, emit=None):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    return glb_material(name, color, rough=rough, metal=metal, emit=emit)


def blob(name, m, rx, ry, rz, x=0, y=0, z=0, parent=None, coll=None, rot=None, seg=SEG):
    return _set(fw.sphere(name, P(x, y, z), (rx, rz, ry), m, parent, coll, seg), rot)


def block(name, m, sx, sy, sz, x=0, y=0, z=0, parent=None, coll=None, rot=None, bevel=None):
    b = min(sx, sy, sz) * .22 if bevel is None else bevel
    return _set(fw.rbox(name, (sx, sz, sy), P(x, y, z), b, m, parent, coll, seg=3), rot)


def spike(name, m, r, h, x=0, y=0, z=0, parent=None, coll=None, rot=None, seg=12):
    return _set(fw.cyl(name, r, h, P(x, y, z), m, parent, coll, seg=seg, r2=0.0), rot)


def pole(name, m, r, h, x=0, y=0, z=0, parent=None, coll=None, rot=None, seg=14, r2=None):
    return _set(fw.cyl(name, r, h, P(x, y, z), m, parent, coll, seg=seg, r2=r2), rot)


def torus(name, m, R, r, x=0, y=0, z=0, parent=None, coll=None, rot=None, arc=2 * math.pi, seg=(28, 10)):
    """The page's TorusGeometry: the ring lies in the page's XY plane."""
    nu, nv = seg
    closed = arc >= 2 * math.pi - 1e-6
    cols = nu if closed else nu + 1
    verts, faces = [], []
    for i in range(cols):
        u = arc * i / nu
        for j in range(nv):
            v = 2 * math.pi * j / nv
            cx, cy = (R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u)
            verts.append(P(cx, cy, r * math.sin(v)))
    for i in range(nu):
        i2 = (i + 1) % cols
        for j in range(nv):
            j2 = (j + 1) % nv
            faces.append((i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    o = fw._obj(name, me, m, coll)
    return _set(fw._place(o, P(x, y, z), parent), rot)


def dome(name, m, r, x=0, y=0, z=0, parent=None, coll=None, rot=None, frac=.5, scale=(1, 1, 1), seg=SEG):
    """The top part of a ball (SphereGeometry with thetaLength = frac * pi),
    closed with a flat floor. scale is the page's (x, y, z)."""
    nu, nv = seg, max(4, int(seg * frac))
    th = math.pi * frac
    verts = [P(0, 1, 0)]
    for j in range(1, nv + 1):
        t = th * j / nv
        for i in range(nu):
            a = 2 * math.pi * i / nu
            verts.append(P(math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)))
    faces = [(0, 1 + (i + 1) % nu, 1 + i) for i in range(nu)]
    for j in range(nv - 1):
        b0, b1 = 1 + j * nu, 1 + (j + 1) * nu
        for i in range(nu):
            i2 = (i + 1) % nu
            faces.append((b0 + i, b0 + i2, b1 + i2, b1 + i))
    last = 1 + (nv - 1) * nu
    faces.append(tuple(last + i for i in range(nu)))
    sx, sy, sz = scale
    verts = [(v[0] * r * sx, v[1] * r * sz, v[2] * r * sy) for v in verts]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = fw._obj(name, me, m, coll)
    return _set(fw._place(o, P(x, y, z), parent), rot)


def flat(name, m, pts, x=0, y=0, z=0, parent=None, coll=None, rot=None, thick=.05, sx=1.0, s=1.0):
    """A thin fin or wing from a 2D outline, like the page's ShapeGeometry after
    rotateX(pi/2): outline (u, v) lies flat at page (u * sx, 0, v)."""
    pts = [(u * sx * s, v * s) for u, v in pts]
    if sx < 0:
        pts = pts[::-1]
    bm = bmesh.new()
    top = [bm.verts.new(P(u, thick / 2, v)) for u, v in pts]
    face = bm.faces.new(top)
    bmesh.ops.triangulate(bm, faces=[face])
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z -= thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = fw._obj(name, me, m, coll)
    return _set(fw._place(o, P(x, y, z), parent), rot)


def bezier_outline(start, curves, n=8):
    """Points along cubic Bezier segments, as the page's bezierCurveTo."""
    pts, cur = [start], np.array(start, float)
    for c1, c2, end in curves:
        c1, c2, end = map(np.array, (c1, c2, end))
        for i in range(1, n + 1):
            t = i / n
            p = (1 - t) ** 3 * cur + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * end
            pts.append(tuple(p))
        cur = end
    return pts[:-1]


def eyes(prefix, r, gap, x, y, z, parent, coll, turn=0.0):
    """The page's eyes(): white balls with an ink pupil and a shine. Returns
    the two eye nodes; their page-y scale is the blink."""
    white = mat('eye-white', '#ffffff', rough=.25)
    ink = mat('ink', '#1b1b3a', rough=.3)
    out = []
    for s, side in ((-1, 'L'), (1, 'R')):
        e = node(f'{prefix}eye-{side}', x + s * gap, y, z, parent, coll, rot=(0, s * turn, 0))
        blob(f'{prefix}eye-{side}-white', white, r, r, r, 0, 0, 0, e, coll, seg=16)
        blob(f'{prefix}eye-{side}-pupil', ink, .52 * r, .52 * r, .4 * r, -s * .1 * r, .04 * r, .7 * r, e, coll, seg=12)
        blob(f'{prefix}eye-{side}-shine', white, .15 * r, .15 * r, .1 * r, (-s * .1 + .22) * r, .3 * r, 1.02 * r, e, coll, seg=8)
        out.append(e)
    return out


def chain(prefix, parent, n, dx, dy, dz, coll, x=0, y=0, z=0):
    """The page's K.chain: n nested joints, each (dx, dy, dz) from the last."""
    js, p = [], node(f'{prefix}0', x, y, z, parent, coll)
    js.append(p)
    for k in range(1, n):
        p = node(f'{prefix}{k}', dx, dy, dz, p, coll)
        js.append(p)
    return js


# ---------------------------------------------------------------- clips

def blink(t, period, at=.55, length=.2):
    """Eye scale for a blink once a loop (1 = open)."""
    u = ((t / period) - at) % 1.0 * period
    return 1 - .88 * math.sin(math.pi * u / length) if u < length else 1.0


def clip(name, root, seconds, pose):
    """Sample pose(O, t) over one loop and key the nodes that move. O maps a
    node's base name to the node; a pose sets O[...].location via P(...),
    rotation via Q(...) and scale, in absolute terms each frame."""
    O = {o.name.split('.')[0]: o for o in [root] + list(root.children_recursive)}
    nodes = [o for o in O.values() if o.type == 'EMPTY' and o.name.split('.')[0] != 'variants']
    rest = {o: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for o in nodes}
    n = int(round(seconds * FPS))
    frames = []
    for fr in range(n + 1):
        for o, (l, q, s) in rest.items():
            o.location, o.rotation_quaternion, o.scale = l, q, s
        pose(O, fr / FPS)
        frames.append({o: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for o in nodes})
    def moves(o, i):
        f0 = frames[0][o][i]
        if i == 1:
            return any(abs(abs(f[o][1].dot(f0)) - 1) > 1e-7 for f in frames)
        return any((f[o][i] - f0).length > 1e-5 for f in frames)
    paths = ('location', 'rotation_quaternion', 'scale')
    channels = {o: [p for i, p in enumerate(paths) if moves(o, i)] for o in nodes}
    moving = [o for o in nodes if channels[o]]
    act = bpy.data.actions.new(name)
    for o in moving:
        o.animation_data_create()
        o.animation_data.action = act
        prev = None
        for fr, f in enumerate(frames):
            l, q, s = f[o]
            if prev is not None and q.dot(prev) < 0:
                q = -q
            prev = q
            o.location, o.rotation_quaternion, o.scale = l, q, s
            for path in channels[o]:  # only what moves: lighter GLBs
                o.keyframe_insert(path, frame=fr)
    # park the clip on an NLA track, so the next clip gets its own action
    for o in moving:
        slot = o.animation_data.action_slot  # one action, one slot per object
        tr = o.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 0, act)
        st.action_slot = slot
        st.name = name
        tr.mute = True
        o.animation_data.action = None
    for o, (l, q, s) in rest.items():
        o.location, o.rotation_quaternion, o.scale = l, q, s
    return act


def show_clip(root, name, frame=0):
    """Pose the character at one frame of a parked clip (for previews and
    posters). The curves are evaluated here and the tracks stay muted: the
    exported GLB reads the action slots itself, and Blender's own playback of
    these muted per-object strips is not needed."""
    for o in [root] + list(root.children_recursive):
        ad = o.animation_data
        if not ad:
            continue
        ad.action = None  # the GLB exporter can leave one assigned
        for tr in ad.nla_tracks:
            tr.mute = True
            if tr.name != name:
                continue
            for st in tr.strips:
                bag = st.action.layers[0].strips[0].channelbag(st.action_slot)
                for fc in bag.fcurves:
                    getattr(o, fc.data_path)[fc.array_index] = fc.evaluate(frame)
