"""Pieces shared by the 2D scene scripts: faces and quick toy parts."""
import math
import fw
from fw import Path, inflate, toy, ball, circle


def surface(obj, x, y):
    """World Y of obj's front surface at sprite point (x, y)."""
    hit, loc, *_ = obj.ray_cast((x, -5.0, -y), (0, 1, 0))
    return loc.y if hit else 0.0


def eye(name, body, x, y, r, coll, look=(0.25, 0.0)):
    """Big friendly eye: a white dome, a dark pupil, a highlight dot."""
    s = surface(body, x, y)
    white = toy('eye-white', '#ffffff', rough=0.3)
    dark = toy('eye-pupil', '#1e1530', rough=0.25, coat=0.6)
    shine = toy('eye-shine', '#ffffff', rough=0.2, emit='#ffffff', emit_strength=2.0)
    ball(name + '-white', (x, s + r * 0.15, -y), (r, r * 0.55, r), white, coll)
    px, py = x + look[0] * r, y + look[1] * r
    pr = r * 0.62
    ball(name + '-pupil', (px, s - r * 0.38, -py), (pr, pr * 0.5, pr), dark, coll)
    ball(name + '-shine', (px + pr * 0.35, s - r * 0.62, -(py - pr * 0.38)), r * 0.2, shine, coll)
    ball(name + '-shine2', (px - pr * 0.35, s - r * 0.6, -(py + pr * 0.4)), r * 0.09, shine, coll)


def dot_eye(name, body, x, y, r, coll):
    """Small shiny bead eye, for little characters seen at 30-60 px."""
    s = surface(body, x, y)
    dark = toy('eye-pupil', '#1e1530', rough=0.25, coat=0.6)
    shine = toy('eye-shine', '#ffffff', rough=0.2, emit='#ffffff', emit_strength=2.0)
    ball(name + '-pupil', (x, s - r * 0.2, -y), (r, r * 0.6, r), dark, coll)
    ball(name + '-shine', (x + r * 0.35, s - r * 0.7, -(y - r * 0.35)), r * 0.32, shine, coll)


def eyes(body, x, y, s, coll, r=None, look=(0.2, 0.0), name='eye'):
    """A pair of big eyes s apart from the middle (x, y)."""
    r = r or s * 0.75
    for k, d in (('L', -1), ('R', 1)):
        eye(f'{body.name}-{name}{k}', body, x + d * s, y, r, coll, look)


def face_decal(P, x, y, s, ink=fw.INK, cheek='#ff5f8f', smile=1.0):
    """Smile and cheeks painted on a decal, under eyes at (x ± s, y)."""
    w = s * 0.55 * smile
    P.stroke(Path().M(x - w, y + s * 0.85).Q(x, y + s * 1.35, x + w, y + s * 0.85), s * 0.16, ink, closed=False)
    for d in (-1, 1):
        P.fill(Path().ellipse(x + d * s * 1.45, y + s * 0.9, s * 0.42, s * 0.26), cheek, .5)


def tube(pts, w, w2=None):
    """Outline of a thick round-capped stroke along pts (box units), width w
    (tapering to w2), as a Path that inflate() can puff."""
    import numpy as np
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    t = np.linspace(0, 1, len(p))[:, None]
    r = (w + ((w2 if w2 is not None else w) - w) * t) / 2
    left, right = p + nrm * r, p - nrm * r
    out = list(map(tuple, left))
    a0 = math.atan2(nrm[-1, 1], nrm[-1, 0])
    out += [(p[-1, 0] + r[-1, 0] * math.cos(a0 - math.pi * k / 12), p[-1, 1] + r[-1, 0] * math.sin(a0 - math.pi * k / 12))
            for k in range(1, 12)]
    out += list(map(tuple, right[::-1]))
    a1 = math.atan2(-nrm[0, 1], -nrm[0, 0])
    out += [(p[0, 0] + r[0, 0] * math.cos(a1 - math.pi * k / 12), p[0, 1] + r[0, 0] * math.sin(a1 - math.pi * k / 12))
            for k in range(1, 12)]
    path = Path()
    path.subs.append(out)
    return path


def blobs(circles, cx, cy, n=480):
    """One smooth outline around overlapping circles [(x, y, r), ...], seen
    from (cx, cy) (the union must be star-shaped from there: clouds, crowns)."""
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        dx, dy = math.cos(a), math.sin(a)
        best = 0.0
        for x, y, r in circles:
            ox, oy = cx - x, cy - y
            b = ox * dx + oy * dy
            c = ox * ox + oy * oy - r * r
            disc = b * b - c
            if disc >= 0:
                best = max(best, -b + math.sqrt(disc))
        pts.append((cx + dx * best, cy + dy * best))
    p = Path()
    p.subs.append(pts)
    return p


def sleepy_decal(P, x, y, s, ink=fw.INK, cheek='#ff5f8f'):
    """Closed happy eyes, a small smile and cheeks, painted."""
    for d in (-1, 1):
        P.stroke(Path().M(x + d * s - s * .45, y).Q(x + d * s, y + s * .5, x + d * s + s * .45, y), s * .2, ink, closed=False)
    face_decal(P, x, y, s, ink, cheek, smile=.8)


def curve(*ctrl, n=24):
    """Points along a quadratic (3 points) or cubic (4 points) curve."""
    pts = []
    for i in range(n + 1):
        t = i / n
        if len(ctrl) == 3:
            k = ((1 - t) ** 2, 2 * (1 - t) * t, t * t)
        else:
            k = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
        pts.append((sum(a * c[0] for a, c in zip(k, ctrl)), sum(a * c[1] for a, c in zip(k, ctrl))))
    return pts


def sprite(scene, model, key, ar, build, anchor=(.5, .5), px=512, faces='front', variant=None, **kw):
    """A sprite spec for render_2d: `key` is the file name (the code's model key)."""
    return dict(name=key, model=model, variant=variant, file=f'2d/{scene}/{key}.webp', ar=ar,
                anchor=list(anchor), px=px, faces=faces, build=build, **kw)


def mix(c1, c2, t):
    """Blend two '#rrggbb' colours."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(a, b))


def part(name, path, color, ar, coll, layer=0.0, puff=0.6, rough=0.42, image=None, flat=0.0, mat=None):
    """One puffed toy piece in a flat colour (or a decal image)."""
    m = mat or toy(name + '-m', color, rough=rough, image=image)
    return inflate(name, path, m, ar, layer=layer, puff=puff, coll=coll, flat=flat)


def on(body, x, y, lift=0.004):
    """Layer just in front of body's surface at (x, y), for pieces stuck on it."""
    return surface(body, x, y) - lift
