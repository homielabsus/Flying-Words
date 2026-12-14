"""Put sprites together the way the page does, for previews and contact sheets."""
import os, math, tempfile
import bpy
import numpy as np
from mathutils import Vector
import fw

FONT = 'C:/Windows/Fonts/ARLRDBD.TTF'  # Arial Rounded MT Bold, the page's 2nd font (previews only)
TMP = tempfile.mkdtemp(prefix='fwsheet-')


def load(file):
    return fw.load_rgba(os.path.join(fw.ART, file))


def assemble(entry, width, part_rot=None):
    """Body plus its parts as the code places them, `width` px wide body.
    Returns (rgba, (ax, ay)): the picture and where the body's anchor is in it."""
    body = fw.resize(load(entry['file']), width, max(1, round(width * entry['ar'])))
    bh, bw = body.shape[:2]
    pieces = []
    for p in entry.get('parts', []):
        w = max(1, round(width * p['size']))
        img = fw.resize(load(p['file']), w, max(1, round(w * p['ar'])))
        if p.get('alpha', 1) < 1:
            img[..., 3] *= p['alpha']
        kx = p['anchor'][0]
        if p.get('sx', 1) < 0:  # drawn mirrored about its anchor
            img, kx = mirror(img), 1 - kx
        ax = entry['anchor'][0] * bw + p['at'][0] * width
        ay = entry['anchor'][1] * bh + p['at'][1] * width
        x = round(ax - kx * img.shape[1])
        y = round(ay - p['anchor'][1] * img.shape[0])
        pieces.append((p.get('behind', False), img, x, y))
    xs = [0] + [x for _, _, x, _ in pieces] + [bw] + [x + i.shape[1] for _, i, x, _ in pieces]
    ys = [0] + [y for _, _, _, y in pieces] + [bh] + [y + i.shape[0] for _, i, _, y in pieces]
    x0, y0 = min(xs), min(ys)
    out = np.zeros((max(ys) - y0, max(xs) - x0, 4), np.float32)
    for behind, img, x, y in pieces:
        if behind:
            fw.paste(out, img, x - x0, y - y0)
    fw.paste(out, body, -x0, -y0)
    for behind, img, x, y in pieces:
        if not behind:
            fw.paste(out, img, x - x0, y - y0)
    return out, (entry['anchor'][0] * bw - x0, entry['anchor'][1] * bh - y0)


def mirror(img):
    return img[:, ::-1].copy()


def text_mask(text, px):
    """White-on-transparent text, `px` = font size in pixels. Returns alpha."""
    fw.reset()
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = text
    cu.font = bpy.data.fonts.load(FONT)
    cu.size = 1.0
    o = fw.link(bpy.data.objects.new('t', cu))
    o.rotation_euler = (math.pi / 2, 0, 0)
    m = bpy.data.materials.new('w')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1, 1, 1, 1)
    outn = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], outn.inputs[0])
    cu.materials.append(m)
    bpy.context.view_layer.update()
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
    pad = 0.25
    # a fixed em box: descender to ascender, so every line sits alike
    z0, z1 = -0.3 - pad, 0.95 + pad
    W = int(math.ceil((x1 - x0 + 2 * pad) * px))
    H = int(math.ceil((z1 - z0) * px))
    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    cam.ortho_scale = max(W, H) / px
    co = fw.link(bpy.data.objects.new('c', cam))
    co.location = ((x0 + x1) / 2, -5, (z0 + z1) / 2)
    co.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.scene.camera = co
    sc = fw.render_setup(W, H, samples=16)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.filter_size = 1.0
    img = fw.render_to(os.path.join(TMP, 'text.png'))
    return img[..., 3]


def label(text, px, color=fw.INK):
    a = text_mask(text, px)
    img = np.zeros(a.shape + (4,), np.float32)
    img[..., :3] = fw.srgb(color)
    img[..., 3] = a
    return img
