"""Build, render and describe the 2D sprites of one scene.

  blender -b --factory-startup -P art/tools/render_2d.py -- <scene> [sprite ...]
      builds art/blender/2d-<scene>.blend from tools/scenes2d/<scene>.py,
      then renders it.
  blender -b art/blender/2d-<scene>.blend -P art/tools/render_2d.py [-- sprite ...]
      renders the .blend as it is (after hand edits).

Each sprite is a collection; it is rendered in the code's box (1 wide, ar
tall), at 2x, given its ink outline, scaled down and saved as WebP. Then
manifest.json is updated for the scene."""
import sys, os, json, importlib, tempfile, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import fw

SS = 2  # supersampling


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return a


def strip(spec):
    s = {k: v for k, v in spec.items() if k != 'build'}
    if 'parts' in s:
        s['parts'] = [{k: v for k, v in p.items() if k != 'build'} for p in s['parts']]
    return s


def mesh_bounds(coll):
    dg = bpy.context.evaluated_depsgraph_get()
    xs, zs = [], []
    for o in coll.all_objects:
        if o.type != 'MESH':
            continue
        e = o.evaluated_get(dg)
        m = e.matrix_world
        for v in e.data.vertices:
            w = m @ v.co
            xs.append(w.x)
            zs.append(w.z)
    return min(xs), max(xs), -max(zs), -min(zs)  # x0, x1, y0, y1 in box units (y down)


def fit(coll, ar, anchor, margin, sunk=False):
    """Scale the sprite about its anchor so it and its outline stay inside the box.
    A sunk sprite's base goes below the bottom edge (into the ground) and is cut there."""
    x0, x1, y0, y1 = mesh_bounds(coll)
    ax, ay = anchor[0], anchor[1] * ar
    s = 1.0
    for lo, hi, a, lim in ((x0, x1, ax, 1.0), (y0, y1, ay, ar)):
        # an anchor on the box edge (a tree's foot) stays there: that side may be cut
        if lo < margin and a - lo > 1e-6 and a > margin:
            s = min(s, (a - margin) / (a - lo))
        if hi > lim - margin and hi - a > 1e-6 and a < lim - margin and not (sunk and lim == ar):
            s = min(s, (lim - margin - a) / (hi - a))
    if s < 0.999:
        A = Vector((ax, 0, -ay))
        M = Matrix.Translation(A) @ Matrix.Scale(s, 4) @ Matrix.Translation(-A)
        for o in coll.all_objects:
            if o.parent is None:
                o.matrix_world = M @ o.matrix_world
    return s


def sizes(spec, part=None):
    W, H = spec['px'], round(spec['px'] * spec['ar'])  # px is the long side
    if spec['ar'] > 1:
        W, H = round(spec['px'] / spec['ar']), spec['px']
    out_px = fw.OUTLINE * max(W, H)  # the body's outline, in final pixels
    if part:
        w = max(2, round(W * part['size'] / 2) * 2)
        return w, max(2, round(w * part['ar'])), out_px
    return W, H, out_px


def build(scene, only):
    mod = importlib.import_module('scenes2d.' + scene)
    specs = mod.sprites()  # the .blend always holds the whole scene
    fw.reset()
    built = set()
    for s in specs:
        for item in [s] + s.get('parts', []):
            if item['name'] in built:  # the same part placed twice
                continue
            built.add(item['name'])
            c = fw.collection(item['name'])
            item['build'](c)
            if item.get('fit', True):
                w, h, out_px = sizes(s, None if item is s else item)
                margin = (out_px * (1 + fw.INNER / fw.OUTLINE / 2) + 4) / w
                item['fit_scale'] = round(fit(c, item['ar'], item['anchor'], margin, item.get('sunk', False)), 4)
                if 'joint' in item and item['fit_scale'] < .999:
                    raise SystemExit(f"{item['name']}: too big for its box (fit {item['fit_scale']}); "
                                     "scaling it would move the joint")
    meta = [strip(s) for s in specs]
    bpy.context.scene['fw_sprites'] = json.dumps(meta)
    bpy.context.scene['fw_scene'] = scene
    os.makedirs(os.path.join(fw.ART, 'blender'), exist_ok=True)
    path = os.path.join(fw.ART, 'blender', f'2d-{scene}.blend')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    return [m for m in meta if not only or m['name'] in only]


def render_one(item, w, h, out_px, tmp):
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    for lc in vl.layer_collection.children:
        lc.exclude = lc.name != item['name']
    for o in list(sc.collection.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    ar = item['ar']
    fw.ortho_camera(0.5, -ar / 2, max(1.0, ar))
    fw.studio(center=(0.5, 0, -ar / 2), scale=max(1.0, ar))
    fw.render_setup(w * SS, h * SS, samples=128, freestyle=item.get('lines', True))
    if item.get('lines', True):
        fw.freestyle_lines(fw.INNER / fw.OUTLINE * out_px * SS)
    raw = fw.render_to(os.path.join(tmp, item['name'] + '.png'))
    ink = item.get('outline', fw.INK)  # a sprite may ask for another colour, or none
    img = fw.outline(raw, out_px * SS, ink) if ink else raw.copy()
    j = item.get('joint')
    if j:
        # Open the outline where a part's root comes out from under the body,
        # in a cone around the pivot, so body and part join without a seam.
        hh, ww = raw.shape[:2]
        yy, xx = np.mgrid[:hh, :ww] + .5
        dx, dy = xx - j['at'][0] * ww, yy - j['at'][1] * hh
        m = ((dx < 0) & (np.abs(dy) < -dx * math.tan(math.radians(j['cone'])))
             & (np.hypot(dx, dy) < j['r'] * ww + 1.5 * out_px * SS))
        img[m] = raw[m]
    img = fw.downsample(img, SS)
    # a sprite standing on its anchor at the bottom edge (coral, trees) may be cut there
    bottom = 0 if item.get('ground') else img[-2:, :, 3].max()
    edge = max(img[:2, :, 3].max(), bottom, img[:, :2, 3].max(), img[:, -2:, 3].max())
    path = os.path.join(fw.ART, item['file'])
    fw.save_image(img, path, quality=85)
    return dict(w=w, h=h, bytes=os.path.getsize(path), touches_edge=bool(edge > 0.05))


def main():
    a = args()
    if bpy.data.filepath and 'fw_sprites' in bpy.context.scene:
        scene = bpy.context.scene['fw_scene']
        meta = json.loads(bpy.context.scene['fw_sprites'])
        if a:
            meta = [m for m in meta if m['name'] in a]
    else:
        scene, only = a[0], a[1:]
        meta = build(scene, only)
    tmp = tempfile.mkdtemp(prefix='fw2d-')
    entries = []
    done_parts = {}  # a part the code draws twice (mirrored wings) is one file
    for s in meta:
        W, H, out_px = sizes(s)
        r = done_parts[s['file']] = render_one(s, W, H, out_px, tmp)  # a part may reuse the body's file
        e = dict(model=s['model'], variant=s.get('variant'), scene=scene, file=s['file'], w=r['w'], h=r['h'],
                 ar=s['ar'], anchor=s['anchor'], faces=s['faces'], bytes=r['bytes'])
        if r['touches_edge']:
            print('WARNING: touches the edge:', s['file'])
        parts = []
        for p in s.get('parts', []):
            w, h, _ = sizes(s, p)
            if p['file'] not in done_parts:
                done_parts[p['file']] = render_one(p, w, h, out_px, tmp)
            rp = done_parts[p['file']]
            pe = dict(model=p['model'], file=p['file'], w=rp['w'], h=rp['h'], ar=p['ar'], anchor=p['anchor'],
                      size=p['size'], at=p['at'], behind=p['behind'], bytes=rp['bytes'])
            for k in ('sx', 'rot', 'alpha', 'moves'):  # how the code draws it, where it matters
                if k in p:
                    pe[k] = p[k]
            parts.append(pe)
        if parts:
            e['parts'] = parts
        entries.append(e)
        print('rendered', s['file'], r)
    man_path = os.path.join(fw.ART, 'manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else \
        {'version': 1, 'blender': bpy.app.version_string, '2d': [], '3d': [], 'posters': [], 'looks': []}
    man['blender'] = bpy.app.version_string.split(' ')[0]
    done = {e['file'] for e in entries}
    man['2d'] = [e for e in man['2d'] if e['file'] not in done] + entries
    man['2d'].sort(key=lambda e: (e['scene'], e['file']))
    fw.write_json(man_path, man)


main()
