"""Shared helpers for the Flying Words art: scene setup, toy materials, the
"inflate" modeller for 2D sprites, a small numpy painter for decals, the ink
outline pass and WebP output. Imported by the other scripts in art/tools/.
Runs inside Blender (4.2+; made with 5.2 LTS); needs only bpy and numpy."""
import bpy, math, os, json
import numpy as np
from mathutils import Vector, geometry

TOOLS = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(TOOLS)
TAU = math.pi * 2

INK = '#1b1b3a'
SUN, PINK, PURPLE, PAPER = '#ffd23f', '#ff7ac6', '#8b5cf6', '#fff7ec'

# Outline width, as a fraction of the long side of a full-size sprite.
OUTLINE = 0.0225
INNER = 0.009


# ---------------------------------------------------------------- colours

def srgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(h, a=1.0):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = srgb(h)
    return (f(r), f(g), f(b), a)


# ---------------------------------------------------------------- scene

def reset():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                 bpy.data.lights, bpy.data.cameras, bpy.data.images, bpy.data.actions,
                 bpy.data.node_groups, bpy.data.metaballs, bpy.data.fonts):
        for d in list(coll):
            coll.remove(d)
    sc = bpy.context.scene
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    return sc


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in p.children:
        p.children.link(c)
    return c


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def render_setup(w, h, samples=96, transparent=True, freestyle=False):
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'OPTIX'
        p.get_devices()
        for d in p.devices:
            d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
    except Exception:
        sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = transparent
    r.use_freestyle = freestyle
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0
    sc.view_settings.gamma = 1
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    r.image_settings.color_depth = '16'
    sc.world = sc.world or bpy.data.worlds.new('World')
    return sc


def world(color='#c9cde6', strength=0.55):
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = lin(color)
    bg.inputs['Strength'].default_value = strength


def area_light(name, loc, target, energy, size, color='#ffffff'):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.size, L.color = energy, size, srgb(color)
    o = link(bpy.data.objects.new(name, L))
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(center=(0.5, 0, -0.3), scale=1.0, rim=('#ffffff', '#ffffff')):
    """The house lighting: a soft key from the top, slightly left; a soft fill;
    a gentle rim from behind; a pale ambient world for soft occlusion.
    Camera looks along +Y, so 'front' is -Y."""
    cx, cy, cz = center
    s = scale
    area_light('key', (cx - 1.6 * s, cy - 3.2 * s, cz + 3.4 * s), center, 260 * s * s, 5.0 * s)
    area_light('fill', (cx + 3.0 * s, cy - 3.0 * s, cz + 0.2 * s), center, 70 * s * s, 4.0 * s, '#fff1e0')
    area_light('rimL', (cx - 2.4 * s, cy + 2.6 * s, cz + 2.0 * s), center, 120 * s * s, 1.6 * s, rim[0])
    area_light('rimR', (cx + 2.4 * s, cy + 2.6 * s, cz + 1.4 * s), center, 90 * s * s, 1.6 * s, rim[1])
    world('#c9cde6', 0.55)


def ortho_camera(cx, cz, scale, y=-10.0):
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = scale
    cam.clip_start, cam.clip_end = 0.01, 100
    o = link(bpy.data.objects.new('cam', cam))
    o.location = (cx, y, cz)
    o.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.scene.camera = o
    return o


# ---------------------------------------------------------------- materials

def toy(name, color, rough=0.42, metal=0.0, coat=0.3, emit=None, emit_strength=1.0, image=None):
    """Satin vinyl: Principled BSDF only. `image` (a bpy image) replaces the
    base colour through the object's UV map."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.25
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = emit_strength
    if image is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = image
        t.interpolation = 'Cubic'
        t.extension = 'EXTEND'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    m.diffuse_color = lin(color)
    return m


# ---------------------------------------------------------------- 2D paths

class Path:
    """Canvas-like path in sprite box units (x right, y down, 1 wide).
    Curves are flattened to polylines as they are added."""

    def __init__(self):
        self.subs = []

    def M(self, x, y):
        self.subs.append([(x, y)])
        return self

    def L(self, x, y):
        self.subs[-1].append((x, y))
        return self

    def Q(self, cx, cy, x, y, n=20):
        x0, y0 = self.subs[-1][-1]
        for i in range(1, n + 1):
            t = i / n
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            self.subs[-1].append((a * x0 + b * cx + c * x, a * y0 + b * cy + c * y))
        return self

    def C(self, c1x, c1y, c2x, c2y, x, y, n=28):
        x0, y0 = self.subs[-1][-1]
        for i in range(1, n + 1):
            t = i / n
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.subs[-1].append((a * x0 + b * c1x + c * c2x + d * x, a * y0 + b * c1y + c * c2y + d * y))
        return self

    def ellipse(self, cx, cy, rx, ry, rot=0.0, n=72):
        cr, sr = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(n):
            a = TAU * i / n
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        self.subs.append(pts)
        return self

    def Z(self):
        return self

    def polys(self):
        out = []
        for s in self.subs:
            p = np.array(s, dtype=np.float64)
            if len(p) > 2 and np.hypot(*(p[0] - p[-1])) < 1e-9:
                p = p[:-1]
            out.append(p)
        return out


def circle(cx, cy, r, n=64):
    return Path().ellipse(cx, cy, r, r, 0, n)


def resample(poly, h):
    """Even spacing ~h along a closed polyline."""
    p = np.vstack([poly, poly[:1]])
    seg = np.hypot(*(np.diff(p, axis=0).T))
    L = seg.sum()
    n = max(12, int(round(L / h)))
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, L, n, endpoint=False)
    x = np.interp(t, s, p[:, 0])
    y = np.interp(t, s, p[:, 1])
    return np.stack([x, y], 1)


def signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def inside(pts, poly):
    """Even-odd point in polygon for many points."""
    x, y = pts[:, 0][:, None], pts[:, 1][:, None]
    a = poly
    b = np.roll(poly, -1, axis=0)
    ax, ay, bx, by = a[:, 0][None], a[:, 1][None], b[:, 0][None], b[:, 1][None]
    cond = (ay > y) != (by > y)
    with np.errstate(divide='ignore', invalid='ignore'):
        xi = ax + (y - ay) * (bx - ax) / (by - ay)
    return (np.sum(cond & (x < xi), axis=1) % 2) == 1


def seg_dist(pts, poly):
    a = poly
    b = np.roll(poly, -1, axis=0)
    out = np.full(len(pts), np.inf)
    for i0 in range(0, len(pts), 20000):
        P = pts[i0:i0 + 20000][:, None, :]
        ab = (b - a)[None]
        ap = P - a[None]
        t = np.clip(np.sum(ap * ab, -1) / np.maximum(np.sum(ab * ab, -1), 1e-12), 0, 1)
        d = np.hypot(*(ap - ab * t[..., None]).transpose(2, 0, 1))
        out[i0:i0 + 20000] = d.min(1)
    return out


# ---------------------------------------------------------------- inflate

def inflate(name, path, mat, ar, layer=0.0, puff=0.7, h=1 / 150, coll=None, flat=0.0, back=False):
    """A soft-toy part from a 2D outline: the shape is filled and puffed up
    like a balloon (z = puff * sqrt(u), where u solves a Poisson equation on
    the shape, so a disc becomes a half ball when puff = 1). `layer` pushes
    the part back (+Y, away from the camera). `flat` caps the height, for
    pressed shapes such as stripes and spots. The UV map is the sprite box,
    so a decal image painted in box units lines up. `back` also builds the
    rear half, for parts that need to be closed."""
    polys = path.polys() if isinstance(path, Path) else [path]
    poly = max(polys, key=lambda p: abs(signed_area(p)))
    if signed_area(poly) < 0:
        poly = poly[::-1]
    B = resample(poly, h)
    nb = len(B)
    lo, hi = B.min(0), B.max(0)
    dy = h * math.sqrt(3) / 2
    ys = np.arange(lo[1] + dy / 2, hi[1], dy)
    pts = []
    for j, y in enumerate(ys):
        xs = np.arange(lo[0] + (h / 2 if j % 2 else 0), hi[0], h)
        pts.append(np.stack([xs, np.full_like(xs, y)], 1))
    G = np.vstack(pts) if pts else np.zeros((0, 2))
    if len(G):
        G = G[inside(G, B)]
        G = G[seg_dist(G, B) > 0.55 * h]
    V2 = np.vstack([B, G])
    verts = [Vector((float(x), float(y))) for x, y in V2]
    edges = [(i, (i + 1) % nb) for i in range(nb)]
    out = geometry.delaunay_2d_cdt(verts, edges, [list(range(nb))], 1, 1e-9)
    ov, of = out[0], out[2]
    P = np.array([(v.x, v.y) for v in ov])
    F = [tuple(f) for f in of]
    n = len(P)
    # neighbours and boundary
    E = {}
    for f in F:
        for i in range(len(f)):
            e = tuple(sorted((f[i], f[(i + 1) % len(f)])))
            E[e] = E.get(e, 0) + 1
    nbrs = [[] for _ in range(n)]
    bnd = np.zeros(n, bool)
    for (a, b), c in E.items():
        nbrs[a].append(b)
        nbrs[b].append(a)
        if c == 1:
            bnd[a] = bnd[b] = True
    deg = np.array([len(x) for x in nbrs])
    K = deg.max()
    NB = np.array([x + [i] * (K - len(x)) for i, x in enumerate(nbrs)])
    pad = np.array([[j >= len(x) for j in range(K)] for x in nbrs])
    # Poisson: lap(u) = -4, u = 0 on the boundary. Start from a distance guess.
    d = seg_dist(P, B)
    u = d * (2 * d.max() - d)
    k = h * h * deg
    for _ in range(1600):
        s = np.where(pad, 0.0, u[NB]).sum(1)
        un = (s + k) / np.maximum(deg, 1)
        un[bnd] = 0
        u = un
    z = puff * np.sqrt(np.maximum(u, 0))
    if flat:
        z = np.minimum(z, flat)
    me = bpy.data.meshes.new(name)
    co = [(float(x), float(layer - zz), float(-y)) for (x, y), zz in zip(P, z)]
    faces = [f[::-1] for f in F]
    if back:
        off = n
        co += [(float(x), float(layer + zz), float(-y)) for (x, y), zz in zip(P, z)]
        faces += [tuple(i + off for i in f) for f in F]
        # weld rim
    me.from_pydata(co, [], faces)
    if back:
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bm.to_mesh(me)
        bm.free()
    uv = me.uv_layers.new(name='UVMap')
    lo_uv = np.array([(c[0], 1 - (-c[2]) / ar) for c in co])
    loops = np.zeros(len(me.loops) * 2)
    vidx = np.zeros(len(me.loops), int)
    me.loops.foreach_get('vertex_index', vidx)
    uv.data.foreach_set('uv', lo_uv[vidx].ravel())
    me.shade_smooth()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    link(o, coll)
    return o


# ---------------------------------------------------------------- simple solids

def _obj(name, me, mat, coll):
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    link(o, coll)
    return o


def ball(name, c, r, mat, coll=None, seg=48):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = _obj(name, me, mat, coll)
    o.location = c
    o.scale = r if isinstance(r, (tuple, list)) else (r, r, r)
    return o


def box2d(x, y):
    """Sprite box point (x right, y down) to world XZ (camera looks along +Y)."""
    return (x, -y)


def apply_all(objs):
    for o in objs:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


# ---------------------------------------------------------------- painter

class Paint:
    """A tiny numpy canvas in sprite box units, for decals on inflated parts.
    Straight-alpha RGBA float image, row 0 = top."""

    def __init__(self, px, ar, bg=None):
        self.W = px
        self.H = max(2, int(round(px * ar)))
        self.ar = ar
        self.s = px  # px per box unit
        self.img = np.zeros((self.H, self.W, 4), np.float32)
        if bg:
            self.img[...] = (*srgb(bg), 1)

    def _cover(self, polys, stroke=None, soft=0.0):
        allp = np.vstack(polys)
        pad = (stroke or 0) + 2 / self.s + soft
        x0 = max(0, int((allp[:, 0].min() - pad) * self.s))
        x1 = min(self.W, int((allp[:, 0].max() + pad) * self.s) + 2)
        y0 = max(0, int((allp[:, 1].min() - pad) * self.s))
        y1 = min(self.H, int((allp[:, 1].max() + pad) * self.s) + 2)
        if x1 <= x0 or y1 <= y0:
            return None
        yy, xx = np.mgrid[y0:y1, x0:x1]
        pts = np.stack([(xx.ravel() + .5) / self.s, (yy.ravel() + .5) / self.s], 1)
        d = np.full(len(pts), np.inf)
        ins = np.zeros(len(pts), bool)
        for p in polys:
            d = np.minimum(d, seg_dist(pts, p))
            if stroke is None:
                ins ^= inside(pts, p)
        if stroke is None:
            k = 1 / soft if soft else self.s
            cov = np.clip(0.5 + np.where(ins, d, -d) * k, 0, 1)
        else:
            cov = np.clip(0.5 + (stroke / 2 - d) * self.s, 0, 1)
        return (slice(y0, y1), slice(x0, x1)), cov.reshape(y1 - y0, x1 - x0)

    def _blend(self, where, cov, color, alpha):
        if where is None:
            return
        sl, c = where, cov * alpha
        dst = self.img[sl]
        col = np.array(srgb(color), np.float32)
        a0 = dst[..., 3]
        a = c + a0 * (1 - c)
        rgb = (col * c[..., None] + dst[..., :3] * (a0 * (1 - c))[..., None]) / np.maximum(a, 1e-6)[..., None]
        dst[..., :3] = rgb
        dst[..., 3] = a

    def fill(self, path, color, alpha=1.0, soft=0.0):
        polys = path.polys() if isinstance(path, Path) else [path]
        r = self._cover(polys, soft=soft)
        if r:
            self._blend(r[0], r[1], color, alpha)
        return self

    def stroke(self, path, width, color, alpha=1.0, closed=True):
        polys = path.polys() if isinstance(path, Path) else [path]
        if not closed:
            # an open polyline: a closed copy that runs back over itself
            polys = [np.vstack([p, p[::-1][1:-1]]) for p in polys]
        r = self._cover(polys, stroke=width)
        if r:
            self._blend(r[0], r[1], color, alpha)
        return self

    def image(self, name):
        im = bpy.data.images.new(name, self.W, self.H, alpha=True)
        im.pixels.foreach_set(self.img[::-1].ravel())
        im.pack()
        return im


# ---------------------------------------------------------------- render + post

def load_rgba(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()  # row 0 = top


def save_image(rgba, path, quality=85, fmt=None):
    """Write a straight-alpha float RGBA array (row 0 = top) as WebP or PNG."""
    h, w = rgba.shape[:2]
    im = bpy.data.images.new('__out', w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).ravel())
    fmt = fmt or ('WEBP' if path.lower().endswith('.webp') else 'PNG')
    im.file_format = fmt
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.filepath_raw = path
    if fmt == 'WEBP':
        im.save(filepath=path, quality=quality)
    else:
        im.save(filepath=path)
    bpy.data.images.remove(im)


def dilate(a, r):
    """Grey-scale dilation of a 2D array by a disc of radius r px."""
    r = int(round(r))
    H = [a]
    cur = a
    for k in range(1, r + 1):
        nxt = cur.copy()
        nxt[:, k:] = np.maximum(nxt[:, k:], a[:, :-k])
        nxt[:, :-k] = np.maximum(nxt[:, :-k], a[:, k:])
        H.append(nxt)
        cur = nxt
    out = np.zeros_like(a)
    for dy in range(-r, r + 1):
        w = int(math.floor(math.sqrt(max(0, r * r - dy * dy)) + 0.5))
        src = H[w]
        if dy == 0:
            out = np.maximum(out, src)
        elif dy > 0:
            out[dy:] = np.maximum(out[dy:], src[:-dy])
        else:
            out[:dy] = np.maximum(out[:dy], src[-dy:])
    return out


def over(fg, bg):
    """Straight-alpha 'fg over bg'."""
    fa, ba = fg[..., 3:4], bg[..., 3:4]
    a = fa + ba * (1 - fa)
    rgb = (fg[..., :3] * fa + bg[..., :3] * ba * (1 - fa)) / np.maximum(a, 1e-6)
    return np.concatenate([rgb, a], -1)


def downsample(rgba, f):
    """Box-filter by an integer factor, in premultiplied space."""
    h, w = rgba.shape[:2]
    h2, w2 = h // f, w // f
    x = rgba[:h2 * f, :w2 * f]
    pm = np.concatenate([x[..., :3] * x[..., 3:4], x[..., 3:4]], -1)
    pm = pm.reshape(h2, f, w2, f, 4).mean((1, 3))
    a = pm[..., 3:4]
    return np.concatenate([pm[..., :3] / np.maximum(a, 1e-6), a], -1)


def resize(rgba, w2, h2):
    """Area-average resize (like a browser's high quality downscale)."""
    h, w = rgba.shape[:2]
    pm = np.concatenate([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3:4]], -1).astype(np.float64)

    def axis_matrix(n, m):
        M = np.zeros((m, n))
        sc = n / m
        for i in range(m):
            a, b = i * sc, (i + 1) * sc
            for j in range(int(a), min(n, int(math.ceil(b)))):
                M[i, j] = max(0, min(b, j + 1) - max(a, j))
        return M / M.sum(1, keepdims=True)

    Ry, Rx = axis_matrix(h, h2), axis_matrix(w, w2)
    out = np.einsum('ij,jkc->ikc', Ry, pm)
    out = np.einsum('kj,ijc->ikc', Rx, out)
    a = out[..., 3:4]
    return np.concatenate([out[..., :3] / np.maximum(a, 1e-6), a], -1).astype(np.float32)


def outline(rgba, px, color=INK):
    """Ink outline around everything opaque, px wide (at this resolution)."""
    d = dilate(rgba[..., 3], px)
    ink = np.zeros_like(rgba)
    ink[..., :3] = srgb(color)
    ink[..., 3] = d
    return over(rgba, ink)


def freestyle_lines(px, color=INK):
    """Thin ink lines where parts overlap (silhouettes and open borders)."""
    sc = bpy.context.scene
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('lines')
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_contour = False
    ls.select_external_contour = False
    st = ls.linestyle
    st.color = srgb(color)
    st.thickness = px
    st.caps = 'ROUND'
    return ls


def render_to(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return load_rgba(path)


def alpha_bbox(rgba, thr=0.02):
    a = rgba[..., 3] > thr
    ys, xs = np.where(a)
    if not len(xs):
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def gradient(w, h, stops):
    """Vertical background gradient, stops [(t, '#hex'), ...]."""
    t = (np.arange(h) + .5) / h
    cols = np.array([srgb(c) for _, c in stops])
    ts = np.array([s for s, _ in stops])
    rgb = np.stack([np.interp(t, ts, cols[:, i]) for i in range(3)], 1)
    out = np.ones((h, w, 4), np.float32)
    out[..., :3] = rgb[:, None, :]
    return out


def paste(dst, src, x, y):
    """Composite src over dst with its top-left at (x, y)."""
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    dst[y0:y1, x0:x1] = over(src[y0 - y:y1 - y, x0 - x:x1 - x], dst[y0:y1, x0:x1])
    return dst


def write_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


# ---------------------------------------------------------------- 3D parts

def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.2
    link(o, coll)
    o.parent = parent
    o.location = loc
    return o


def _place(o, loc, parent, rot=None):
    o.parent = parent
    o.location = loc
    if rot:
        o.rotation_euler = rot
    return o


def rbox(name, size, loc, bevel, mat, parent=None, coll=None, seg=4):
    """A rounded box (bevel kept as a modifier, applied on export)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    o = _obj(name, me, mat, coll)
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width = min(bevel, min(size) * 0.49)
    m.segments = seg
    m.limit_method = 'NONE'
    m.harden_normals = True
    me.shade_smooth()
    return _place(o, loc, parent)


def cyl(name, r, depth, loc, mat, parent=None, coll=None, rot=None, seg=24, bevel=0.0, r2=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    bm.to_mesh(me)
    bm.free()
    o = _obj(name, me, mat, coll)
    me.shade_smooth()
    if bevel:
        m = o.modifiers.new('bevel', 'BEVEL')
        m.width = bevel
        m.segments = 3
        m.limit_method = 'ANGLE'
        m.harden_normals = True
    return _place(o, loc, parent, rot)


def sphere(name, loc, r, mat, parent=None, coll=None, seg=24):
    """A ball with its scale baked into the mesh (so transforms stay clean)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1)
    rr = r if isinstance(r, (tuple, list)) else (r, r, r)
    for v in bm.verts:
        v.co.x *= rr[0]
        v.co.y *= rr[1]
        v.co.z *= rr[2]
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = _obj(name, me, mat, coll)
    return _place(o, loc, parent)


def tube_curve(name, pts, radius, mat, parent=None, coll=None, loc=(0, 0, 0)):
    """A rounded tube along a smooth path (converted to a mesh)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts):
        p.co = c
        p.handle_left_type = p.handle_right_type = 'AUTO'
    cu.resolution_u = 8
    tmp = bpy.data.objects.new(name + '_c', cu)
    link(tmp, coll)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    me.materials.clear()
    o = _obj(name, me, mat, coll)
    me.shade_smooth()
    return _place(o, loc, parent)


def swatches(names, parent, coll=None, loc=(0, 0, 0)):
    """A tiny hidden triangle per material, so every variant material is in
    the GLB even when no visible mesh uses it. The page hides the node."""
    holder = empty('variants', loc, parent, coll)
    for i, n in enumerate(names):
        me = bpy.data.meshes.new('swatch-' + n)
        e = 0.002
        me.from_pydata([(i * e * 3, 0, 0), (i * e * 3 + e, 0, 0), (i * e * 3, 0, e)], [], [(0, 1, 2)])
        me.materials.append(bpy.data.materials[n])
        o = bpy.data.objects.new('swatch-' + n, me)
        link(o, coll)
        o.parent = holder
    return holder


def glb_material(name, color, rough=0.42, metal=0.0, emit=None):
    """A GLB-safe material: base colour, roughness, metallic, emission at
    strength 1 (so no extension three.js r128 does not know)."""
    return toy(name, color, rough=rough, metal=metal, coat=0, emit=emit, emit_strength=1.0)
