"""Build, export and describe the characters of one 3D world.

  blender -b --factory-startup -P art/tools/export_3d.py -- <world> [character ...]

Builds art/blender/3d-<world>.blend from tools/worlds3d/<world>.py, exports
one GLB per character to art/3d/<world>/<name>.glb (glTF binary, modifiers
applied, +Y up so the character faces +Z, no Draco/meshopt/KTX2), renders a
preview of each (art/previews/3d-<world>-<name>.png) and updates
manifest.json. A full run (no character names) also renders the world's poster,
art/3d/<world>/poster.webp (1280x720, at most 150 KB), from the world module's
poster(roots), and its contact sheet, art/previews/3d-<world>.webp."""
import sys, os, json, importlib, tempfile, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import fw, sheets


def args():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def objects_of(root):
    return [root] + list(root.children_recursive)


def tris_and_height(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    tris, zs = 0, []
    for o in objs:
        if o.type != 'MESH' or o.name.startswith('swatch-'):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        zs += [(e.matrix_world @ v.co).z for v in me.vertices]
        e.to_mesh_clear()
    return tris, max(zs) - min(zs), min(zs)


def page_colours(objs):
    """The page renders with three.js' default linear output and plain hex
    colours (K.flat(0x23c9b6)). So that a GLB colour shows the same hex, the
    material colours are written as their sRGB values. Returns an undo list."""
    def enc(c):
        return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    undo, seen = [], set()
    for o in objs:
        for slot in getattr(o, 'material_slots', []):
            m = slot.material
            if not m or m.name in seen or not m.use_nodes:
                continue
            seen.add(m.name)
            b = m.node_tree.nodes.get('Principled BSDF')
            for key in ('Base Color', 'Emission Color'):
                inp = b.inputs[key]
                old = tuple(inp.default_value)
                undo.append((inp, old))
                inp.default_value = (enc(old[0]), enc(old[1]), enc(old[2]), old[3])
    return undo


def export(root, path):
    clip_names(root)
    undo = page_colours(objects_of(root))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects_of(root):
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True, export_apply=True,
        export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
        export_cameras=False, export_lights=False, export_extras=False,
        export_animations=True, export_animation_mode='ACTIONS', export_frame_range=False,
        export_force_sampling=True, export_optimize_animation_size=True,
        export_draco_mesh_compression_enable=False)
    for inp, old in undo:
        inp.default_value = old


def clip_names(root):
    """Blender keeps action names unique, so a second character's 'walk' is
    'walk.001'. The GLB names each animation after its action: give this
    character's actions their clip (track) names while it is exported."""
    for o in objects_of(root):
        for tr in (o.animation_data.nla_tracks if o.animation_data else []):
            for st in tr.strips:
                if st.action and st.action.name != tr.name:
                    other = bpy.data.actions.get(tr.name)
                    if other:
                        other.name = tr.name + '-other'
                    st.action.name = tr.name


def preview(root, spec, path, frame=0):
    """A transparent render of the character, for the contact sheets."""
    sc = bpy.context.scene
    for o in list(sc.collection.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    p = spec.get('preview', {})
    (cx, cy, cz), tgt = p.get('cam', ((3, -12, 3), (0, 0, 1)))
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = p.get('ortho', 6)
    co = fw.link(bpy.data.objects.new('cam', cam))
    co.location = (cx, cy, cz)
    co.rotation_euler = (Vector(tgt) - Vector((cx, cy, cz))).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    s = cam.ortho_scale / 1.6
    fw.studio(center=tgt, scale=s, rim=p.get('rim', ('#ffffff', '#ffffff')))
    fw.render_setup(p.get('w', 800), p.get('h', 1000), samples=128)
    sc.frame_set(frame)
    if p.get('clip'):  # worlds built with kit3d park each clip on its own NLA track
        from worlds3d import kit3d
        kit3d.show_clip(root, p['clip'], frame)
    mine = set(objects_of(root))
    for name in p.get('hide', []):  # optional parts the page shows one at a time
        mine -= set(objects_of(bpy.data.objects[name]))
    others = [o for o in sc.objects if o.type == 'MESH' and o not in mine and not o.hide_render]
    for o in others:  # only this character in its preview
        o.hide_render = True
    img = fw.render_to(path)
    for o in others:
        o.hide_render = False
    return img


def poster(mod, roots, world):
    """The world's characters together, posed and lit, on the world's sky."""
    sc = bpy.context.scene
    for o in list(sc.collection.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    p = mod.poster(roots)
    cam = bpy.data.cameras.new('poster-cam')
    cam.lens = p.get('lens', 50)
    co = fw.link(bpy.data.objects.new('poster-cam', cam))
    co.location = p['cam']
    co.rotation_euler = (Vector(p['target']) - Vector(p['cam'])).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    fw.studio(center=p['target'], scale=p.get('light', 4.0), rim=p.get('rim', ('#ffffff', '#ffffff')))
    fw.render_setup(1280, 720, samples=128)
    sc.frame_set(p.get('frame', 0))
    img = fw.render_to(os.path.join(tempfile.mkdtemp(), 'poster.png'))
    out = fw.over(img, fw.gradient(1280, 720, p['bg']))
    path = os.path.join(fw.ART, '3d', world, 'poster.webp')
    for q in (85, 80, 75, 70, 65):
        fw.save_image(out, path, quality=q)
        if os.path.getsize(path) <= 150 * 1024:
            break
    print('poster', path, os.path.getsize(path), 'q', q)
    return dict(world=world, file=f'3d/{world}/poster.webp', bytes=os.path.getsize(path))


def contact(world, entries):
    """Every character of the world with its size, triangles and clips."""
    W, CW, CH, PAD = 1800, 420, 480, 24
    cols = (W - PAD) // (CW + PAD)
    rows = math.ceil(len(entries) / cols)
    out = fw.gradient(W, 90 + rows * (CH + PAD) + PAD, [(0, '#eef1fb'), (1, '#d9def0')])
    fw.paste(out, sheets.label(f'{world}: {len(entries)} characters', 34), PAD, 14)
    for i, e in enumerate(entries):
        r, c = divmod(i, cols)
        x0, y0 = PAD + c * (CW + PAD), 90 + r * (CH + PAD)
        img = fw.load_rgba(os.path.join(fw.ART, 'previews', f"3d-{world}-{e['name']}.png"))
        H, Wd = img.shape[:2]
        k = min((CW - 10) / Wd, (CH - 80) / H)
        img = fw.resize(img, max(1, round(Wd * k)), max(1, round(H * k)))
        fw.paste(out, img, x0 + (CW - img.shape[1]) // 2, y0 + (CH - 80 - img.shape[0]) // 2)
        clips = ', '.join(cl['name'] for cl in e['clips'])
        fw.paste(out, sheets.label(f"{e['name']}  {e['bytes'] / 1024:.0f} KB  {e['tris']} tris", 20), x0, y0 + CH - 72)
        fw.paste(out, sheets.label(f"{e['height']} tall  clips: {clips}", 18), x0, y0 + CH - 42)
    path = os.path.join(fw.ART, 'previews', f'3d-{world}.webp')
    fw.save_image(out, path, quality=88)
    print('contact sheet:', path)


def main():
    a = args()
    world, only = a[0], a[1:]
    mod = importlib.import_module('worlds3d.' + world)
    fw.reset()
    sc = bpy.context.scene
    sc.render.fps = getattr(mod, 'FPS', 30)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    specs = mod.characters()
    roots = {}
    for spec in specs:
        coll = fw.collection(spec['name'])
        root = spec['build'](coll)
        for clip, fn, secs in spec.get('clips', []):
            fn(root, secs)
        roots[spec['name']] = root
    os.makedirs(os.path.join(fw.ART, 'blender'), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    blend = os.path.join(fw.ART, 'blender', f'3d-{world}.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    names = {k: r.name for k, r in roots.items()}

    entries = []
    for spec in specs:
        if only and spec['name'] not in only:
            continue
        root = roots[spec['name']]
        sc.frame_set(0)
        tris, height, zmin = tris_and_height(objects_of(root))
        rel = f"3d/{world}/{spec['name']}.glb"
        path = os.path.join(fw.ART, rel)
        export(root, path)
        e = dict(world=world, name=spec['name'], file=rel, height=round(height, 3), origin=spec['origin'],
                 faces='+z', tris=tris, variants=spec.get('variants', []),
                 clips=[dict(name=c, seconds=s, loop=True) for c, _, s in spec.get('clips', [])],
                 bytes=os.path.getsize(path))
        entries.append(e)
        print('exported', rel, e)

    # previews and the poster come from the saved scene: the exporter leaves
    # animation state behind that would override the poses
    bpy.ops.wm.open_mainfile(filepath=blend)
    roots = {k: bpy.data.objects[n] for k, n in names.items()}
    for spec in specs:
        if only and spec['name'] not in only:
            continue
        prev = os.path.join(fw.ART, 'previews', f"3d-{world}-{spec['name']}.png")
        img = preview(roots[spec['name']], spec, os.path.join(tempfile.mkdtemp(), 'p.png'),
                      spec.get('preview', {}).get('frame', 0))
        fw.save_image(img, prev)

    man_path = os.path.join(fw.ART, 'manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else \
        {'version': 1, 'blender': '', '2d': [], '3d': [], 'posters': [], 'looks': []}
    man['blender'] = bpy.app.version_string.split(' ')[0]
    done = {e['file'] for e in entries}
    man['3d'] = sorted([e for e in man['3d'] if e['file'] not in done] + entries, key=lambda e: e['file'])
    if not only:
        pe = poster(mod, roots, world)
        man['posters'] = sorted([q for q in man.get('posters', []) if q['world'] != world] + [pe], key=lambda q: q['world'])
        contact(world, [e for e in man['3d'] if e['world'] == world])
    fw.write_json(man_path, man)


main()
