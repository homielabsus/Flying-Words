"""Check art/manifest.json against the files and the brief's budgets.

  python art/tools/check.py        (any Python 3; Blender's own python works)

Checks that every file in the manifest exists with the recorded size and
pixel size, that budgets hold, that every 2D model() in index.html and every
def3D() world is covered (or marked "skipped": "<reason>"), and prints a
budget table. Exits 1 if anything fails. Soft budgets ("about") only warn."""
import json, os, re, struct, sys

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(ART)
KB, MB = 1000, 1000 * 1000
fails, warns = [], []


def fail(msg):
    fails.append(msg)


def warn(msg):
    warns.append(msg)


def webp_size(path):
    """(w, h) from a WebP header (VP8, VP8L or VP8X)."""
    with open(path, 'rb') as f:
        d = f.read(30)
    if d[:4] != b'RIFF' or d[8:12] != b'WEBP':
        raise ValueError('not a WebP')
    kind = d[12:16]
    if kind == b'VP8 ':
        w, h = struct.unpack('<HH', d[26:30])
        return w & 0x3fff, h & 0x3fff
    if kind == b'VP8L':
        b = int.from_bytes(d[21:25], 'little')
        return (b & 0x3fff) + 1, ((b >> 14) & 0x3fff) + 1
    if kind == b'VP8X':
        return int.from_bytes(d[24:27], 'little') + 1, int.from_bytes(d[27:30], 'little') + 1
    raise ValueError('unknown WebP chunk')


def glb_json(path):
    with open(path, 'rb') as f:
        magic, version, length = struct.unpack('<4sII', f.read(12))
        if magic != b'glTF' or version != 2:
            raise ValueError('not a glTF 2 binary')
        clen, ctype = struct.unpack('<I4s', f.read(8))
        return json.loads(f.read(clen))


def check_file(rel, recorded=None, size=None, budget=None, what=''):
    """File exists; byte count matches the manifest; pixel size; hard budget."""
    path = os.path.join(ART, rel)
    if not os.path.exists(path):
        fail(f'missing: {rel}')
        return 0
    n = os.path.getsize(path)
    if recorded is not None and recorded != n:
        fail(f'{rel}: manifest says {recorded} bytes, file is {n}')
    if size and rel.endswith('.webp'):
        try:
            wh = webp_size(path)
            if tuple(wh) != tuple(size):
                fail(f'{rel}: {wh[0]}x{wh[1]}, manifest/brief says {size[0]}x{size[1]}')
        except ValueError as e:
            fail(f'{rel}: {e}')
    if budget and n > budget:
        fail(f'{rel}: {n / KB:.1f} KB is over the {budget / KB:.0f} KB {what} budget')
    return n


def code_models():
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    keys = re.findall(r"^const ([A-Z][A-Z0-9_]*) = (?:variants\(\(v\) => )?model\('([^']+)'", src, re.M)
    worlds = re.findall(r"def3D\('([^']+)'", src)
    return [k for k, _ in keys], worlds


def main():
    man = json.load(open(os.path.join(ART, 'manifest.json'), encoding='utf-8'))
    rows = []  # (section, name, files, bytes, budget, note)

    # ---- 2D
    scenes, covered, total2d = {}, set(), 0
    for e in man['2d']:
        covered.add(e['model'])
        if 'skipped' in e:
            continue
        long_side = max(e['w'], e['h'])
        cap = 120 * KB if long_side > 512 else 40 * KB
        n = check_file(e['file'], e.get('bytes'), (e['w'], e['h']))
        if n > cap:
            warn(f"{e['file']}: {n / KB:.1f} KB, about {cap / KB:.0f} KB asked")
        files = 1
        for p in e.get('parts', []):
            covered.add(p['model'])
            n += check_file(p['file'], p.get('bytes'), (p['w'], p['h']))
            files += 1
        s = scenes.setdefault(e['scene'], [0, 0])
        s[0] += files
        s[1] += n
    for sc, (files, n) in sorted(scenes.items()):
        total2d += n
        rows.append(('2D scene', sc, files, n, 400 * KB, 'over (about)' if n > 400 * KB else ''))
        if n > 400 * KB:
            warn(f'2D scene {sc}: {n / KB:.0f} KB, about 400 KB asked')
    rows.append(('2D total', 'all scenes', sum(f for f, _ in scenes.values()), total2d, 4 * MB, ''))
    if total2d > 4 * MB:
        fail(f'2D art is {total2d / MB:.2f} MB, over 4 MB')

    keys, worlds = code_models()
    for k in keys:
        if k not in covered:
            fail(f'2D model {k} in index.html has no manifest entry and is not marked skipped')
    for e in man['2d']:
        if 'skipped' in e and not str(e['skipped']).strip():
            fail(f"2D {e['model']}: skipped without a reason")

    # ---- 3D
    per_world = {}
    for e in man['3d']:
        if 'skipped' in e:
            per_world.setdefault(e['world'], [0, 0])
            continue
        n = check_file(e['file'], e.get('bytes'), budget=400 * KB, what='GLB')
        try:
            g = glb_json(os.path.join(ART, e['file']))
            anims = {a.get('name') for a in g.get('animations', [])}
            for c in e.get('clips', []):
                if c['name'] not in anims:
                    fail(f"{e['file']}: clip {c['name']} is not in the GLB (has {sorted(anims)})")
            mats = {m.get('name') for m in g.get('materials', [])}
            for v in e.get('variants', []):
                if v not in mats:
                    fail(f"{e['file']}: variant material {v} is not in the GLB")
        except (ValueError, OSError) as err:
            fail(f"{e['file']}: {err}")
        w = per_world.setdefault(e['world'], [0, 0])
        w[0] += 1
        w[1] += n
    posters = {p['world']: p for p in man['posters']}
    for wd in worlds:
        if wd not in per_world:
            fail(f'3D world {wd} in index.html has no GLBs in the manifest')
        if wd not in posters:
            fail(f'3D world {wd} has no poster')
    for wd, (files, n) in sorted(per_world.items()):
        if n > 1.5 * MB:
            fail(f'3D world {wd}: {n / MB:.2f} MB, over 1.5 MB')
        p = posters.get(wd)
        pn = check_file(p['file'], p.get('bytes'), (1280, 720), 150 * KB, 'poster') if p else 0
        rows.append(('3D world', wd, files, n, 1.5 * MB, ''))
        rows.append(('poster', wd, 1, pn, 150 * KB, ''))

    # ---- looks
    for e in man['looks']:
        if e.get('tile'):
            n = check_file(e['tile'], e.get('tile_bytes'), (256, 256), 25 * KB, 'tile')
            rows.append(('tile', e['look'], 1, n, 25 * KB, 'opaque' if e.get('opaque') else 'transparent'))
            proof = os.path.join(ART, 'previews', 'looks', f"{e['look']}-tile-3x3.png")
            if not os.path.exists(proof):
                fail(f"no 3x3 proof for the {e['look']} tile")
        if e.get('ramp'):
            n = check_file(e['ramp'], e.get('ramp_bytes'), (512, 128))
            rows.append(('ramp', e['look'], 1, n, None, ''))
    for look in ('tiger', 'dino', 'choco', 'lava', 'slime', 'diamond', 'glitter', 'galaxy', 'sprinkles', 'melon'):
        if not any(e['look'] == look and e.get('tile') for e in man['looks']):
            fail(f'no tile for the {look} look')
    for look in ('chrome', 'gold', 'diamond', 'ice', 'bubble', 'movie'):
        if not any(e['look'] == look and e.get('ramp') for e in man['looks']):
            fail(f'no ramp for the {look} look')

    # ---- sources
    bdir = os.path.join(ART, 'blender')
    for f in sorted(os.listdir(bdir)) if os.path.isdir(bdir) else []:
        n = os.path.getsize(os.path.join(bdir, f))
        if n > 25 * MB:
            fail(f'blender/{f}: {n / MB:.1f} MB, over 25 MB')

    # ---- table
    print(f"{'section':<10} {'name':<14} {'files':>5} {'size':>10} {'budget':>10}  note")
    for sec, name, files, n, cap, note in rows:
        size = f'{n / MB:.2f} MB' if n >= MB else f'{n / KB:.1f} KB'
        b = '' if cap is None else (f'{cap / MB:.1f} MB' if cap >= MB else f'{cap / KB:.0f} KB')
        print(f'{sec:<10} {name:<14} {files:>5} {size:>10} {b:>10}  {note}')
    skipped = [e for e in man['2d'] + man['3d'] if 'skipped' in e]
    print(f"\n2D models in the code: {len(keys)}, covered: {sum(k in covered for k in keys)}; "
          f"3D worlds: {len(worlds)}, covered: {sum(w in per_world for w in worlds)}")
    for e in skipped:
        print(f"skipped: {e.get('model') or e.get('name')} {e.get('variant') or ''}: {e['skipped']}")
    for w in warns:
        print('WARN', w)
    for f in fails:
        print('FAIL', f)
    print('\nOK' if not fails else f'\n{len(fails)} problem(s)')
    sys.exit(1 if fails else 0)


main()
