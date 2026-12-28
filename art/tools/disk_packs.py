"""Writes the copies a page opened straight from disk (file://) uses: art/2d/<scene>/pictures.js (the scene's
pictures), art/3d/<world>/models.js (the world's models) and art/looks/pictures.js (the letter looks' tiles and
ramps), each file as data.

python art/tools/disk_packs.py        (any Python 3; run it after changing a picture in art/2d or art/looks, or a model in art/3d)
A browser will not save a canvas that holds image files read from disk, nor fetch a file from disk, so there
index.html loads these instead. A served page never asks for them. design_check.py fails when one is out of date."""
import base64
import json
import os

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {'2d': ('.webp', 'image/webp', 'pictures.js'), '3d': ('.glb', 'model/gltf-binary', 'models.js'),
         'looks': ('.webp', 'image/webp', 'pictures.js')}


def pack(folder):
    """folder: '2d/<scene>', '3d/<world>' or 'looks'"""
    ext, mime, _ = KINDS[folder.split('/')[0]]
    d = os.path.join(ART, *folder.split('/'))
    files = {f'{folder}/{f}': f'data:{mime};base64,' + base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode()
             for f in sorted(os.listdir(d)) if f.endswith(ext)}
    return 'Object.assign(window.toyPack, ' + json.dumps(files, indent=0) + ');\n'


def target(folder):
    return os.path.join(ART, *folder.split('/'), KINDS[folder.split('/')[0]][2])


if __name__ == '__main__':
    for kind in KINDS:
        for g in [kind] if kind == 'looks' else [f'{kind}/{s}' for s in sorted(os.listdir(os.path.join(ART, kind)))]:  # looks is one folder
            with open(target(g), 'w', encoding='utf-8', newline='\n') as f:
                f.write(pack(g))
            print(g, os.path.getsize(target(g)) // 1024, 'KB')
