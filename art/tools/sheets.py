"""Put sprites together the way the page does, for previews and contact sheets."""
import os
import numpy as np
import fw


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
        ax = entry['anchor'][0] * bw + p['at'][0] * width
        ay = entry['anchor'][1] * bh + p['at'][1] * width
        x = round(ax - p['anchor'][0] * img.shape[1])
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
