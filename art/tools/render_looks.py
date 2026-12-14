"""Letter materials: seamless tiles and gradient ramps the word's letters wear.

  blender -b --factory-startup -P art/tools/render_looks.py -- [look ...]

A tile is a real 3D surface rendered straight down with an orthographic
camera. Its 2x2 (or more) pattern is surrounded by copies of itself, and the
lights are suns, so shadows and occlusion at the edges match the opposite
edge and the tile repeats perfectly. Each tile gets a 3x3 proof sheet in
previews/looks/. Output is 256x256 WebP (rendered at 512 and scaled down)."""
import sys, os, json, math, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import fw

TILE = 256
SS = 2


def sun(name, direction, energy, angle, color='#ffffff'):
    L = bpy.data.lights.new(name, 'SUN')
    L.energy, L.angle, L.color = energy, math.radians(angle), fw.srgb(color)
    o = fw.link(bpy.data.objects.new(name, L))
    o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    return o


def top_camera():
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = 1.0
    o = fw.link(bpy.data.objects.new('cam', cam))
    o.location = (0.5, 0.5, 5)
    bpy.context.scene.camera = o
    return o


def tile_lights():
    # key from the top left (as on the characters), a soft fill, ambient world
    sun('key', (0.45, -0.55, -1.0), 2.4, 35)
    sun('fill', (-0.5, 0.4, -1.0), 0.5, 30, '#fff1e0')
    fw.world('#e2dcef', 0.5)


def repeat(build, n=3):
    """Build the pattern for every tile in an n x n block around the middle one."""
    r = n // 2
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            build(i, j)


# ---------------------------------------------------------------- looks

def choco():
    """Chocolate bar: 2x2 glossy segments, each a soft pillow with a pressed
    panel, in grooves."""
    milk = fw.toy('choco', '#8c5634', rough=.34, coat=.45)
    top = fw.toy('choco-top', '#a3683f', rough=.32, coat=.45)
    floor = fw.toy('choco-groove', '#4a2814', rough=.4, coat=.2)
    me = bpy.data.meshes.new('floor')
    me.from_pydata([(-2, -2, 0), (3, -2, 0), (3, 3, 0), (-2, 3, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(floor)
    fw.link(bpy.data.objects.new('floor', me))

    def seg(i, j):
        for a in (.25, .75):
            for b in (.25, .75):
                x, y = i + a, j + b
                fw.rbox(f'seg{i}{j}{a}{b}', (.44, .44, .16), (x, y, .06), .1, milk, seg=6)
                fw.rbox(f'pan{i}{j}{a}{b}', (.25, .25, .06), (x, y, .14), .035, top, seg=4)
    repeat(seg)
    return dict(kind='tile', opaque=True)


# ---- helpers for the other looks

def catcher():
    """A shadow-catcher floor: transparent tiles keep the soft shadows their
    shapes cast, so they sit on the page's colour like real bumps."""
    me = bpy.data.meshes.new('catcher')
    me.from_pydata([(-2, -2, 0), (3, -2, 0), (3, 3, 0), (-2, 3, 0)], [], [(0, 1, 2, 3)])
    o = fw.link(bpy.data.objects.new('catcher', me))
    o.is_shadow_catcher = True
    return o


def floor(m):
    me = bpy.data.meshes.new('floor')
    me.from_pydata([(-2, -2, 0), (3, -2, 0), (3, 3, 0), (-2, 3, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    return fw.link(bpy.data.objects.new('floor', me))


def stroke(name, pts, radii, m, flat=.4):
    """A tapered, flattened stroke along a smooth path (tiger stripes)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for p, (x, y), r in zip(sp.bezier_points, pts, radii):
        p.co = (x, y, 0)
        p.radius = r
        p.handle_left_type = p.handle_right_type = 'AUTO'
    cu.resolution_u = 12
    tmp = fw.link(bpy.data.objects.new(name + '_c', cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    for v in me.vertices:
        v.co.z *= flat
    me.materials.clear()
    me.materials.append(m)
    me.shade_smooth()
    return fw.link(bpy.data.objects.new(name, me))


def prism(name, outline, height, m, loc=(0, 0, 0), rot=0.0, bevel=.0, flat_shade=False):
    """A 2D outline pushed up into a slab, edges rounded by a bevel."""
    import bmesh
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += height
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = fw.link(bpy.data.objects.new(name, me))
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, 4, 'ANGLE'
        b.harden_normals = True
    if not flat_shade:
        me.shade_smooth()
    return o


def star(r_out, r_in, n=5, rot=math.pi / 2):
    return [((r_out if k % 2 == 0 else r_in) * math.cos(rot + k * math.pi / n),
             (r_out if k % 2 == 0 else r_in) * math.sin(rot + k * math.pi / n)) for k in range(2 * n)]


def smooth(pts, rounds=2):
    for _ in range(rounds):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        pts = out
    return pts


def scatter(n, gap, seed):
    """n points in the unit tile, at least `gap` apart, also across its edges."""
    import random
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        p = (rnd.random(), rnd.random())
        if all(min(abs(p[0] - q[0]), 1 - abs(p[0] - q[0])) ** 2 + min(abs(p[1] - q[1]), 1 - abs(p[1] - q[1])) ** 2
               >= gap * gap for q in pts):
            pts.append(p)
    return pts, rnd


def tiger():
    """Tiger: soft, tapered dark stripes that sit on the page's orange."""
    m = fw.toy('tiger-stripe', '#2b1405', rough=.42, coat=.35)
    S = [([(.08, 1.03), (.15, .82), (.13, .64), (.2, .44)], [0, .06, .05, 0]),
         ([(.46, .58), (.52, .36), (.49, .17), (.55, -.04)], [0, .055, .06, 0]),
         ([(.79, .99), (.85, .78), (.82, .6), (.87, .42)], [0, .06, .05, 0]),
         ([(.31, .31), (.35, .17), (.32, .03)], [0, .04, 0]),
         ([(.66, .5), (.7, .36), (.67, .24)], [0, .035, 0])]

    def b(i, j):
        for k, (pts, rr) in enumerate(S):
            stroke(f't{i}{j}{k}', [(x + i, y + j) for x, y in pts], rr, m, flat=.45)
    repeat(b)
    catcher()
    return dict(kind='tile')


def dino():
    """Dino scales: rows of rounded scales, a few with a bright spot."""
    g1 = fw.toy('scale', '#45c25c', rough=.38, coat=.4)
    g2 = fw.toy('scale-dark', '#2f9a48', rough=.38, coat=.4)
    hi = fw.toy('scale-spot', '#c9f76b', rough=.35, coat=.4)
    cells = [(.25, .25, g1, True), (.75, .25, g2, False), (0, .75, g2, False), (.5, .75, g1, False)]

    def b(i, j):
        for k, (x, y, m, spot) in enumerate(cells):
            fw.sphere(f's{i}{j}{k}', (x + i, y + j, 0), (.245, .26, .12), m, seg=32)
            if spot:
                fw.sphere(f'h{i}{j}{k}', (x + i - .03, y + j + .03, .085), (.08, .08, .04), hi, seg=16)
    repeat(b)
    catcher()
    return dict(kind='tile')


def lava():
    """Lava cracks: dark rock plates with glowing lava in the gaps."""
    glow = fw.toy('lava-glow', '#ff6a10', rough=.5, coat=0, emit='#ff5a0a', emit_strength=1.6)
    rock = fw.toy('lava-rock', '#3a1610', rough=.55, coat=.15)
    floor(glow)
    seeds = [(.18, .22), (.62, .14), (.88, .5), (.42, .58), (.12, .78), (.7, .86)]
    d = .017
    for (sx, sy) in seeds:
        poly = [(-1, -1), (2, -1), (2, 2), (-1, 2)]
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for (qx, qy) in seeds:
                    qx2, qy2 = qx + di, qy + dj
                    if (qx2, qy2) == (sx, sy):
                        continue
                    nx, ny = qx2 - sx, qy2 - sy
                    ln = math.hypot(nx, ny)
                    nx, ny = nx / ln, ny / ln
                    mx, my = (sx + qx2) / 2, (sy + qy2) / 2
                    poly = clip(poly, lambda p: (p[0] - mx) * nx + (p[1] - my) * ny + d)
        poly = smooth(poly, 2)

        def b(i, j, poly=poly, sx=sx, sy=sy):
            prism(f'r{i}{j}{sx}', [(x + i, y + j) for x, y in poly], .07, rock, bevel=.03)
        repeat(b)
    return dict(kind='tile', opaque=True)


def clip(poly, f):
    """Keep the part of a polygon where f(p) <= 0."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        fa, fb = f(a), f(b)
        if fa <= 0:
            out.append(a)
        if (fa <= 0) != (fb <= 0):
            t = fa / (fa - fb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def slime():
    """Slime: a glossy wobbly goo surface with bubbles rising out of it."""
    goo = fw.toy('slime', '#5fd83a', rough=.12, coat=.8)
    bub = fw.toy('slime-bubble', '#d2ff8f', rough=.05, coat=1.0)

    def h(x, y):
        return .025 * math.sin(2 * math.pi * 2 * x) * math.cos(2 * math.pi * (y + .3)) + \
            .018 * math.sin(2 * math.pi * (x + 2 * y))
    n = 96
    verts = [(-1 + 3 * a / n, -1 + 3 * c / n, 0) for c in range(n + 1) for a in range(n + 1)]
    verts = [(x, y, h(x, y)) for x, y, _ in verts]
    faces = [(c * (n + 1) + a, c * (n + 1) + a + 1, (c + 1) * (n + 1) + a + 1, (c + 1) * (n + 1) + a)
             for c in range(n) for a in range(n)]
    me = bpy.data.meshes.new('goo')
    me.from_pydata(verts, [], faces)
    me.materials.append(goo)
    me.shade_smooth()
    fw.link(bpy.data.objects.new('goo', me))
    B = [(.2, .3, .1), (.7, .2, .065), (.57, .7, .13), (.14, .82, .055), (.88, .58, .05), (.38, .5, .04)]

    def b(i, j):
        for k, (x, y, r) in enumerate(B):
            fw.sphere(f'b{i}{j}{k}', (x + i, y + j, h(x, y) + .25 * r), r, bub, seg=32)
    repeat(b)
    return dict(kind='tile', opaque=True)


def diamond():
    """Diamond facets: faceted gems on a pale ground, with two sparkles."""
    ground = fw.toy('gem-ground', '#dff4ff', rough=.25, coat=.4)
    gems = [fw.toy('gem-a', '#cdeeff', rough=.04, metal=.25, coat=1.0),
            fw.toy('gem-b', '#8fcaff', rough=.04, metal=.25, coat=1.0)]
    spark = fw.toy('sparkle', '#ffffff', rough=.3, coat=0, emit='#ffffff', emit_strength=2.0)
    floor(ground)
    G = [(.25, .25, 0), (.75, .25, 1), (.25, .75, 1), (.75, .75, 0)]

    def b(i, j):
        for k, (x, y, c) in enumerate(G):
            o = fw.cyl(f'g{i}{j}{k}', .21, .12, (x + i, y + j, .06), gems[c], seg=8, r2=.12,
                       rot=(0, 0, math.pi / 8))
            o.data.shade_flat()
        for k, (x, y, r) in enumerate(((.5, .5, .1), (0, 0, .07))):
            prism(f'sp{i}{j}{k}', star(r, r * .22, 4, 0), .02, spark, loc=(x + i, y + j, .13))
    repeat(b)
    return dict(kind='tile', opaque=True)


def glitter():
    """Glitter: bold metallic flakes, tilted so some catch the light."""
    cols = [fw.toy(f'flake-{k}', c, rough=.18, metal=1.0, coat=.3)
            for k, c in enumerate(('#f4f0ff', '#ffd75e', '#ff8fd8', '#c99cff'))]
    pts, rnd = scatter(22, .17, 11)
    F = [(x, y, rnd.choice(cols), .05 + .025 * rnd.random(), rnd.uniform(-.6, .6), rnd.uniform(-.6, .6),
          rnd.uniform(0, math.pi)) for x, y in pts]

    def b(i, j):
        for k, (x, y, m, r, ax, ay, az) in enumerate(F):
            o = fw.cyl(f'f{i}{j}{k}', r, .012, (x + i, y + j, .05), m, seg=6, rot=(ax, ay, az))
            o.data.shade_flat()
    repeat(b)
    catcher()
    return dict(kind='tile', quality=78)


def galaxy():
    """Galaxy stars: puffy glowing stars and a few tiny dots."""
    gold = fw.toy('star', '#ffe98a', rough=.3, coat=.5, emit='#ffe98a', emit_strength=.5)
    white = fw.toy('star-white', '#ffffff', rough=.3, coat=.5, emit='#ffffff', emit_strength=.8)
    S = [(.28, .3, .13, gold, .2), (.76, .72, .09, gold, -.3), (.8, .18, .055, white, .5)]
    D = [(.52, .46, .02), (.1, .64, .016), (.92, .96, .018), (.4, .9, .022), (.6, .07, .015), (.22, .04, .014)]

    def b(i, j):
        for k, (x, y, r, m, rot) in enumerate(S):
            prism(f's{i}{j}{k}', smooth(star(r, r * .48), 1), .035, m, loc=(x + i, y + j, 0), rot=rot, bevel=.02)
        for k, (x, y, r) in enumerate(D):
            fw.sphere(f'd{i}{j}{k}', (x + i, y + j, r), r, white, seg=16)
    repeat(b)
    catcher()
    return dict(kind='tile')


def sprinkles():
    """Sprinkles: rounded candy rods in party colours."""
    cols = [fw.toy(f'spr-{k}', c, rough=.3, coat=.6) for k, c in
            enumerate(('#ffffff', '#ffd23f', '#5fd0ff', '#7ddc5a', '#b47bff', '#ff7a3a', '#ff4d8d'))]
    pts, rnd = scatter(11, .22, 5)
    R = [(x, y, cols[k % len(cols)], rnd.uniform(0, math.pi)) for k, (x, y) in enumerate(pts)]

    def b(i, j):
        for k, (x, y, m, a) in enumerate(R):
            o = fw.rbox(f'r{i}{j}{k}', (.19, .055, .05), (x + i, y + j, .025), .027, m, seg=5)
            o.rotation_euler = (0, 0, a)
    repeat(b)
    catcher()
    return dict(kind='tile')


def melon():
    """Melon seeds: glossy dark teardrops."""
    m = fw.toy('seed', '#2a1810', rough=.18, coat=.8)
    P = [(.2, .26, .3), (.7, .17, -.25), (.46, .6, .15), (.9, .72, -.35), (.16, .86, .2)]

    def b(i, j):
        for k, (x, y, a) in enumerate(P):
            o = fw.sphere(f'm{i}{j}{k}', (x + i, y + j, .02), (.045, .075, .03), m, seg=32)
            for v in o.data.vertices:  # narrow the top into a point
                t = max(0.0, v.co.y / .075)
                v.co.x *= 1 - .6 * t
            o.rotation_euler = (0, 0, a)
    repeat(b)
    catcher()
    return dict(kind='tile')


LOOKS = {'choco': choco, 'tiger': tiger, 'dino': dino, 'lava': lava, 'slime': slime, 'diamond': diamond,
         'glitter': glitter, 'galaxy': galaxy, 'sprinkles': sprinkles, 'melon': melon}


# ---------------------------------------------------------------- ramps

RAMP_W, RAMP_H = 512, 128
RAMPS = {  # colour, roughness, metallic, coat
    'chrome': ('#f2f2f4', .04, 1.0, 0),
    'gold': ('#ffd870', .12, 1.0, 0),
    'diamond': ('#d6f3ff', .03, .55, 1.0),
    'ice': ('#a8e4ff', .1, .25, .8),
    'bubble': ('#ff9ad6', .25, 0, 1.0),
    'movie': ('#ffbb3a', .05, 1.0, 0),
}


def studio_env():
    """A procedural studio sky: bright above, a dark horizon line, a grey
    floor. Reflected in a round bar it gives the classic metal bands."""
    w = bpy.context.scene.world
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -1, 1
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    el = ramp.color_ramp.elements
    # set so a round bar shows the page's chrome bands top to bottom: white,
    # light grey, a dark line at the middle, bright just under it, grey, white
    stops = [(0, '#ffffff'), (.1, '#c8c8c8'), (.4, '#f4f4f4'), (.495, '#ffffff'), (.5, '#6a6a6a'),
             (.56, '#bdbdbd'), (.785, '#ececec'), (1, '#ffffff')]
    el[0].position, el[0].color = stops[0][0], fw.lin(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], fw.lin(stops[-1][1])
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = fw.lin(c)
    bg.inputs['Strength'].default_value = 1.0


def render_ramp(look):
    fw.reset()
    col, rough, metal, coat = RAMPS[look]
    m = fw.toy('ramp-' + look, col, rough=rough, metal=metal, coat=coat)
    bar = fw.cyl('bar', 1.0, 12, (0, 0, 0), m, seg=128, rot=(0, math.pi / 2, 0))
    bar.data.set_sharp_from_angle(angle=math.radians(30))  # keep the end caps out of the side's normals
    fw.ortho_camera(0, 0, 3.2 * RAMP_W / RAMP_H / 2 * 1.0, y=-5)  # 1.6 of the bar's 2.0 height
    fw.render_setup(RAMP_W * SS, RAMP_H * SS, samples=128, transparent=False)
    studio_env()
    strip = fw.area_light('strip', (0, -4, 3.2), (0, 0, 0), 150, 1.0)  # a long softbox: the gloss streak
    strip.data.shape, strip.data.size, strip.data.size_y = 'RECTANGLE', 20, 1.3
    img = fw.render_to(os.path.join(tempfile.mkdtemp(), look + '.png'))
    img = fw.downsample(img, SS)
    rel = f'looks/{look}-ramp.webp'
    path = os.path.join(fw.ART, rel)
    fw.save_image(img, path, quality=90)
    return rel, os.path.getsize(path)


# ---------------------------------------------------------------- render

def proof(img, path, n=3):
    """n x n repeat of a tile, to show it is seamless."""
    sheet = np.tile(img, (n, n, 1))
    fw.save_image(sheet, path)


def render_tile(look):
    fw.reset()
    info = LOOKS[look]()
    top_camera()
    tile_lights()
    fw.render_setup(TILE * SS, TILE * SS, samples=256, transparent=not info.get('opaque'))
    img = fw.render_to(os.path.join(tempfile.mkdtemp(), look + '.png'))
    img = fw.downsample(img, SS)
    rel = f'looks/{look}-tile.webp'
    path = os.path.join(fw.ART, rel)
    fw.save_image(img, path, quality=info.get('quality', 85))
    proof(fw.load_rgba(path), os.path.join(fw.ART, 'previews', 'looks', f'{look}-tile-3x3.png'))
    return rel, os.path.getsize(path), bool(info.get('opaque'))


def ramp_sheet(names):
    """All ramps stacked, for review."""
    imgs = [fw.load_rgba(os.path.join(fw.ART, 'looks', f'{n}-ramp.webp')) for n in names]
    fw.save_image(np.concatenate(imgs, axis=0), os.path.join(fw.ART, 'previews', 'looks', 'ramps.png'))


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    looks = a or sorted(set(LOOKS) | set(RAMPS))
    man_path = os.path.join(fw.ART, 'manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else \
        {'version': 1, 'blender': '', '2d': [], '3d': [], 'posters': [], 'looks': []}
    old = {e['look']: e for e in man['looks']}
    for look in looks:
        e = dict(look=look, tile=None, ramp=None)
        e.update({k: v for k, v in old.get(look, {}).items() if k in ('tile', 'ramp', 'opaque')})
        if look in LOOKS:
            e['tile'], tb, e['opaque'] = render_tile(look)
            e['tile_size'] = [TILE, TILE]
        if look in RAMPS:
            e['ramp'], rb = render_ramp(look)
            e['ramp_size'] = [RAMP_W, RAMP_H]
        print('look', e)
        old[look] = e
    for e in old.values():
        e.pop('bytes', None), e.pop('w', None), e.pop('h', None)
        for k in ('tile', 'ramp'):
            if e.get(k):
                e[k + '_bytes'] = os.path.getsize(os.path.join(fw.ART, e[k]))
                e[k + '_size'] = [TILE, TILE] if k == 'tile' else [RAMP_W, RAMP_H]
    man['blender'] = bpy.app.version_string.split(' ')[0]
    man['looks'] = sorted(old.values(), key=lambda e: e['look'])
    fw.write_json(man_path, man)
    if any(l in RAMPS for l in looks):
        ramp_sheet(sorted(RAMPS))


main()
