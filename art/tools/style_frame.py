"""The style frame: the 2D clownfish (with its tail), the Robot Disco robot (with
frames of its dance) and the chocolate letter tile, each on its scene's
background, large and small (60 px), in art/previews/style-frame.png.

  blender -b --factory-startup -P art/tools/style_frame.py [-- --compose-only]

Without --compose-only it first re-renders the three pieces with
render_2d.py, export_3d.py and render_looks.py."""
import sys, os, json, math, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import fw, sheets

FONT = 'C:/Windows/Fonts/ARLRDBD.TTF'  # Arial Rounded MT Bold, the page's 2nd font (previews only)
TMP = tempfile.mkdtemp(prefix='fwstyle-')


def run(script, *a):
    exe = bpy.app.binary_path
    subprocess.run([exe, '-b', '--factory-startup', '-P', os.path.join(fw.TOOLS, script), '--', *a], check=True)


# ---------------------------------------------------------------- robot frames

def robot_frames(frames, w, h):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(fw.ART, 'blender', '3d-robots3d.blend'))
    sc = bpy.context.scene
    out = []
    for fr in frames:
        for o in list(sc.collection.objects):
            if o.type in ('LIGHT', 'CAMERA'):
                bpy.data.objects.remove(o)
        cam = bpy.data.cameras.new('cam')
        cam.type = 'ORTHO'
        cam.ortho_scale = 7.2
        co = fw.link(bpy.data.objects.new('cam', cam))
        co.location = (3.4, -12.5, 4.0)
        co.rotation_euler = (Vector((0, 0, 2.9)) - co.location).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = co
        fw.studio(center=(0, 0, 2.9), scale=4.5, rim=('#ff4fd8', '#4dfcff'))
        fw.render_setup(w, h, samples=128)
        sc.frame_set(fr)
        out.append(fw.render_to(os.path.join(TMP, f'robot{fr}.png')))
    return out


# ---------------------------------------------------------------- text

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


def shift(a, dx, dy):
    out = np.zeros_like(a)
    H, W = a.shape[:2]
    dx, dy = int(round(dx)), int(round(dy))
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = a[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return out


def choco_word(text, px, tile):
    """The page's .look-choco: the tile repeating every .46em, clipped to the
    letters, a .045em #2e1608 stroke under the fill, and its drop shadows."""
    M = text_mask(text, px)
    H, W = M.shape
    rep = max(2, round(.46 * px))
    t = fw.resize(tile, rep, rep)
    fill = np.tile(t, (H // rep + 1, W // rep + 1, 1))[:H, :W].copy()
    fill[..., 3] *= M
    stroke = fw.dilate(M, .0225 * px)
    ink = np.zeros((H, W, 4), np.float32)
    ink[..., :3] = fw.srgb('#2e1608')
    hard = ink.copy()
    hard[..., 3] = shift(stroke, .03 * px, .07 * px)
    soft = np.zeros((H, W, 4), np.float32)
    soft[..., 3] = .25 * shift(fw.dilate(stroke, .06 * px), 0, .1 * px)
    ink[..., 3] = stroke
    out = fw.over(hard, soft)
    out = fw.over(ink, out)
    return fw.over(fill, out)


# ---------------------------------------------------------------- compose

def panel(w, h, stops):
    return fw.gradient(w, h, stops)


def disco_floor(img, y0):
    """A few rows of the Robot Disco floor of lights, for context."""
    import colorsys
    H, W = img.shape[:2]
    S = 70
    for j, y in enumerate(range(y0, H, S // 2)):
        for i, x in enumerate(range(-(j % 2) * S // 2, W, S)):
            hue = ((i * .06 + j * .09) % 1)
            l = .34 if (i + j) % 2 else .16
            r, g, b = colorsys.hls_to_rgb(hue, l, .95)
            img[y:y + S // 2 - 3, max(0, x):x + S - 4, :3] = (r, g, b)
    return img


def main():
    if '--compose-only' not in sys.argv:
        run('render_2d.py', 'sea', 'fish-clown')
        run('export_3d.py', 'robots3d')
        run('render_looks.py', 'choco')
    frames = robot_frames([8, 0, 15, 30, 45], 720, 900)
    man = json.load(open(os.path.join(fw.ART, 'manifest.json'), encoding='utf-8'))
    fish = next(e for e in man['2d'] if e['file'] == '2d/sea/fish-clown.webp')
    tile = fw.load_rgba(os.path.join(fw.ART, 'looks', 'choco-tile.webp'))

    W, PH, PAD = 1800, 560, 30
    frame = np.ones((PAD * 4 + PH * 3 + 90, W, 4), np.float32)
    frame[..., :3] = fw.srgb(fw.PAPER)
    title = label('Flying Words - style frame: soft 3D toy', 46)
    fw.paste(frame, title, PAD, 12)

    def caption(img, text, x, y, color=fw.PAPER, px=28):
        fw.paste(img, label(text, px, color), x, y)

    # 1. Under the Sea: the clownfish
    y = 90
    p = panel(W - 2 * PAD, PH, [(0, '#5fe6f4'), (.45, '#22a0da'), (1, '#124a8c')])
    big, _ = sheets.assemble(fish, 640)
    fw.paste(p, big, 40, (PH - big.shape[0]) // 2 + 10)
    small_w = round(60 / fish['ar'])  # body 60 px tall
    sm, _ = sheets.assemble(fish, small_w)
    fw.paste(p, sm, 900, 250)
    fw.paste(p, sheets.mirror(sm), 1060, 250)
    sm40, _ = sheets.assemble(fish, round(40 / fish['ar']))
    fw.paste(p, sm40, 1230, 262)
    caption(p, '2D sprite: FISH + FISH_TAIL (clown)', 40, 16)
    caption(p, 'large', 40, PH - 50)
    caption(p, '60 px tall, mirrored, 40 px', 900, 340)
    fw.paste(frame, p, PAD, y)

    # 2. Robot Disco 3D: the robot and its dance
    y += PH + PAD
    p = panel(W - 2 * PAD, PH, [(0, '#090322'), (.45, '#2a0b5c'), (.62, '#5a1287'), (1, '#12052e')])
    disco_floor(p, 470)
    big = fw.resize(frames[0], 400, 500)
    fw.paste(p, big, 40, 40)
    bb = fw.alpha_bbox(frames[0])
    crop = frames[0][bb[1]:bb[3] + 1, bb[0]:bb[2] + 1]
    s60 = fw.resize(crop, max(1, round(crop.shape[1] * 60 / crop.shape[0])), 60)
    fw.paste(p, s60, 520, 400)
    for i, f in enumerate(frames[1:]):
        fw.paste(p, fw.resize(f, 216, 270), 640 + i * 270, 205)
    caption(p, '3D GLB: robot (three r128, 11.2k tris, 227 KB)', 40, 16)
    caption(p, '60 px', 505, 350)
    caption(p, 'clip "dance", 2 s loop: frames 0, 15, 30, 45', 660, 150)
    fw.paste(frame, p, PAD, y)

    # 3. Letters: the chocolate look
    y += PH + PAD
    p = panel(W - 2 * PAD, PH, [(0, '#ff7ac6'), (1, '#8b5cf6')])
    word = choco_word('Yummy', 210, tile)
    fw.paste(p, word, 30, 60)
    word_s = choco_word('Yummy', 60, tile)
    fw.paste(p, word_s, 30, 400)
    fw.paste(p, fw.resize(tile, 160, 160), 1040, 90)
    sheet = np.tile(tile, (3, 3, 1))
    fw.paste(p, fw.resize(sheet, 300, 300), 1240, 90)
    caption(p, 'letter tile: chocolate (256 px, 1.9 KB)', 40, 16)
    caption(p, 'tile', 1040, 260)
    caption(p, '3×3: seamless', 1240, 400)
    caption(p, 'at 60 px letters', 330, 440)
    fw.paste(frame, p, PAD, y)

    out = os.path.join(fw.ART, 'previews', 'style-frame.png')
    fw.save_image(frame, out)
    print('style frame:', out)


main()
