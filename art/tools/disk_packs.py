"""Writes art/2d/<scene>/pictures.js: the scene's pictures as data, for a page opened straight from disk (file://).

python art/tools/disk_packs.py        (any Python 3; run it after changing a picture in art/2d)
A browser will not save a canvas that holds image files read from disk, so there index.html loads these
instead of the .webp files. A served page never asks for them. design_check.py fails when one is out of date."""
import base64
import json
import os

ART2D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '2d')


def pack(scene):
    d = os.path.join(ART2D, scene)
    pics = {f'2d/{scene}/{f}': 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode()
            for f in sorted(os.listdir(d)) if f.endswith('.webp')}
    return 'Object.assign(window.toyPack, ' + json.dumps(pics, indent=0) + ');\n'


if __name__ == '__main__':
    for s in sorted(os.listdir(ART2D)):
        with open(os.path.join(ART2D, s, 'pictures.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(pack(s))
        print(s, os.path.getsize(os.path.join(ART2D, s, 'pictures.js')) // 1024, 'KB')
