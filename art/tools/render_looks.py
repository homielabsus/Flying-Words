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


LOOKS = {'choco': choco}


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
    return dict(look=look, tile=rel, ramp=None, w=TILE, h=TILE, opaque=bool(info.get('opaque')),
                bytes=os.path.getsize(path))


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    looks = a or list(LOOKS)
    entries = [render_tile(l) for l in looks]
    for e in entries:
        print('look', e)
    man_path = os.path.join(fw.ART, 'manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else \
        {'version': 1, 'blender': '', '2d': [], '3d': [], 'posters': [], 'looks': []}
    man['blender'] = bpy.app.version_string.split(' ')[0]
    done = {e['look'] for e in entries}
    man['looks'] = sorted([e for e in man['looks'] if e['look'] not in done] + entries, key=lambda e: e['look'])
    fw.write_json(man_path, man)


main()
