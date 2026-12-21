"""Writes the copies a page opened straight from disk (file://) uses: art/2d/<scene>/pictures.js (the scene's
pictures) and art/3d/<world>/models.js (the world's models), each file as data.

python art/tools/disk_packs.py        (any Python 3; run it after changing a picture in art/2d or a model in art/3d)
A browser will not save a canvas that holds image files read from disk, nor fetch a file from disk, so there
index.html loads these instead. A served page never asks for them. design_check.py fails when one is out of date."""
import base64
import json
import os

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {'2d': ('.webp', 'image/webp', 'pictures.js'), '3d': ('.glb', 'model/gltf-binary', 'models.js')}


def pack(folder):
    """folder: '2d/<scene>' or '3d/<world>'"""
    ext, mime, _ = KINDS[folder[:2]]
    d = os.path.join(ART, *folder.split('/'))
    files = {f'{folder}/{f}': f'data:{mime};base64,' + base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode()
             for f in sorted(os.listdir(d)) if f.endswith(ext)}
    return 'Object.assign(window.toyPack, ' + json.dumps(files, indent=0) + ');\n'


def target(folder):
    return os.path.join(ART, *folder.split('/'), KINDS[folder[:2]][2])


if __name__ == '__main__':
    for kind in KINDS:
        for s in sorted(os.listdir(os.path.join(ART, kind))):
            with open(target(f'{kind}/{s}'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(pack(f'{kind}/{s}'))
            print(f'{kind}/{s}', os.path.getsize(target(f'{kind}/{s}')) // 1024, 'KB')
