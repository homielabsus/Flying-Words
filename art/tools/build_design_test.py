"""Design test (Toy Box, Under the Sea screen): writes design-test-sea.html, a copy of index.html with
visual-only changes.

python art/tools/build_design_test.py            the test page (needs the original index.html)
python art/tools/build_design_test.py --apply    the same edits into index.html itself, with the sea's
                                                 approved light word hues (done once, 2026-12-14)

Every change is an exact, single-match replacement, so the script fails loudly if index.html moves on.
What changes: how the sea scene is painted (toy sprites, calmer backplate and sand, softer rays,
outlined seaweed and tentacles), the word's hue picked from the scene palette, own icons in place of
device emoji in the toy box and buttons, the logo's look, and the confetti/ring layered behind the word.
What does not: any timing, motion maths, random-number use, event, state, sound, text or element."""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC, DST = os.path.join(ROOT, 'index.html'), os.path.join(ROOT, 'design-test-sea.html')

ICON = 'art/ui/icons/'
ICONS = [  # (selector, icon)
    ('.tab[data-tab="styles"] .ti', 'palette'), ('.tab[data-tab="moves"] .ti', 'clapper'),
    ('.tab[data-tab="scenes"] .ti', 'landscape'), ('.tab[data-tab="emoji"] .ti', 'smiley'),
    ('.tab[data-tab="show"] .ti', 'sliders'),
    ('.tile[data-move="surprise"] .emo', 'dice'), ('.tile[data-look="mix"] .emo', 'dice'),
    ('.tile[data-move="flyin"] .emo', 'rocket'), ('.tile[data-move="bounce"] .emo', 'ball'),
    ('.tile[data-move="zoom"] .emo', 'magnifier'), ('.tile[data-move="spinin"] .emo', 'spiral'),
    ('.tile[data-move="wipe"] .emo', 'wand'), ('.tile[data-move="floatin"] .emo', 'balloon'),
    ('.tile[data-move="growturn"] .emo', 'sprout'), ('.tile[data-move="swivel"] .emo', 'sign'),
    ('.tile[data-move="typewriter"] .emo', 'keyboard'), ('.tile[data-move="rain"] .emo', 'rain'),
    ('.tile[data-move="hop"] .emo', 'kangaroo'), ('.tile[data-move="tornado"] .emo', 'tornado'),
    ('.tile[data-move="slither"] .emo', 'snake'), ('.tile[data-move="magnet"] .emo', 'magnet'),
    ('#dice > span', 'dice'), ('#keepBtn > span', 'camera'), ('#stars .st', 'star'),
    ('#fsPlay > span', 'play'), ('#fsPlay[aria-pressed="true"] > span', 'pause'),
    ('#playBtn .ico', 'play'), ('#playBtn[aria-pressed="true"] .ico', 'pause'),
    ('#shufBtn .ico', 'shuffle'), ('#shufBtn[aria-pressed="false"] .ico', 'arrow'),
    ('label[for="every"] .ico', 'stopwatch'),
    ('#soundBtn .ico', 'speaker-off'), ('#soundBtn[aria-pressed="true"] .ico', 'speaker-on'),
    ('#calmBtn .ico', 'turtle'),
]
# badge and hint: the emoji each icon stands for, read from index.html's own definitions (exact text)
BADGE = {('Move', m): i for m, i in (('flyin', 'rocket'), ('bounce', 'ball'), ('zoom', 'magnifier'), ('spinin', 'spiral'),
                                      ('wipe', 'wand'), ('floatin', 'balloon'), ('growturn', 'sprout'), ('swivel', 'sign'),
                                      ('typewriter', 'keyboard'), ('rain', 'rain'), ('hop', 'kangaroo'), ('tornado', 'tornado'),
                                      ('slither', 'snake'), ('magnet', 'magnet'))}
BADGE[('Look', 'chunky3d')] = 'brick'
FIXED = {'\u2728': 'sparkle', '\U0001F447': 'point'}  # the badge's resting sparkles, the hint's pointing hand


def css(src):
    """The emoji stays where it is, the same size and still in the page's text: it is only made
    invisible, and the icon is painted over exactly that box."""
    emo = dict(FIXED)
    for (kind, ident), ico in BADGE.items():
        m = re.search(r"def%s\(\{ id: '%s', name: '[^']*', emoji: '([^']*)'" % (kind, ident), src)
        emo[m.group(1)] = ico
    states = [sel for sel, _ in ICONS if '[aria-pressed' not in sel]
    out = ['<style>', '/* DESIGN TEST (Toy Box): own icons in place of device emoji. Every emoji keeps its place, its size',
           '   and its text; it is only made invisible, and the icon is painted over the same box. */',
           ',\n'.join(states) + ' { position: relative; visibility: hidden; }',
           ',\n'.join(s + '::before' for s in states) + ' { content: ""; position: absolute; inset: 0; visibility: visible; '
           'background: center / contain no-repeat; }']
    out += [f'{sel}::before {{ background-image: url({ICON}{i}.webp); }}' for sel, i in ICONS]
    out += ['@media (max-width: 480px) {',
            '  #stars .st::before { border-radius: 50%; background: url(' + ICON + 'star.webp) center / 64% no-repeat, '
            'radial-gradient(closest-side, #fff 70%, transparent 72%), conic-gradient(#ffb300 var(--p, 0%), #e6ddf5 0); }',
            '}',
            '/* badge and hint: the emoji sits in .bpi > .eg; with an icon, the glyph is clipped away (it keeps its',
            '   space and stays readable text) and the icon is painted over it */',
            '.bpi { position: relative; }',
            '.bpi::before { content: ""; position: absolute; inset: 0; background: center / contain no-repeat; }']
    out += [f'.bpi[data-e="{e}"] > .eg {{ clip-path: inset(50%); }} .bpi[data-e="{e}"]::before {{ background-image: url({ICON}{i}.webp); }}'
            for e, i in emo.items()]
    return '\n'.join(out) + '\n' + CSS_REST


CSS_REST = (
       '/* the logo: the mascot as a mark, then the name in sun yellow with the house ink outline and drop */\n'
       '.tb-head .logo { display: inline-flex; align-items: center; gap: 4px; }\n'
       '.tb-head .logo::before { content: ""; flex: none; width: 54px; height: 54px; margin: -12px -2px -12px -6px; '
       'background: url(art/ui/mascot.webp) center / contain no-repeat; }\n'
       '.tb-head .logo .look-rainbow .g { filter: drop-shadow(0 3px 0 var(--ink)); }\n'
       '.tb-head .logo .look-rainbow .t { background: none; color: #ffc83d; -webkit-text-fill-color: #ffc83d; '
       '-webkit-text-stroke: 7px var(--ink); paint-order: stroke fill; letter-spacing: .01em; }\n'
       '/* nothing in front of the word: confetti and the ring now pass behind the letters (same timing) */\n'
       '#host { z-index: 3; } #confetti { z-index: 2; } #ring { z-index: 1; }\n'
       '</style>\n</head>')

TOY_JS = r"""/* DESIGN TEST (Toy Box): the approved toy-look pictures for Under the Sea. Each one keeps its code
   model's box and anchor, so every put() and every bit of motion below is the same as before; until a
   picture has arrived, the old drawing stands in. Pictures load the first time they are drawn; one whose
   load was cut short is asked for again a second later. */
const toyPic = (() => { const pics = {}; return (src) => pics[src] || (pics[src] = Object.assign(new Image(), { onload: () => { try { refreshScene(); } catch (e) { /* ignore */ } }, onerror: () => setTimeout(() => { delete pics[src]; }, 1000), src: 'art/' + src })); })();
const toyReady = (im) => im.complete && im.naturalWidth > 0;
function toyModel(M, src) {
  return { get key() { return M.key + (toyReady(toyPic(src)) ? '~toy' : ''); }, ar: M.ar, ax: M.ax, ay: M.ay,
    draw(g) { const im = toyPic(src); if (!toyReady(im)) return M.draw(g); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, 1, M.ar); } };
}
const TOY = {
  FISH: variants((v) => toyModel(FISH(v), '2d/sea/fish-' + v + '.webp')),
  TAIL: variants((v) => toyModel(FISH_TAIL(v), '2d/sea/fish-' + v + '-tail.webp')),
  CORAL: variants((v) => toyModel(CORAL(v), '2d/sea/coral-' + v + '.webp')),
  STARFISH: variants((v) => toyModel(STARFISH(v), '2d/sea/starfish-' + v + '.webp')),
  SHELL: toyModel(SHELL, '2d/sea/shell.webp'), CRAB: toyModel(CRAB, '2d/sea/crab.webp'),
  JELLY: toyModel(JELLY, '2d/sea/jelly.webp'), BUBBLE: toyModel(BUBBLE, '2d/sea/bubble.webp'),
};
function toyFish(c, x, y, s, v, t, p, dir) {
  c.save(); c.translate(x, y); c.scale(dir, 1); c.rotate(Math.sin(t * 2 + p) * .06);
  put(c, TOY.TAIL(v), s * .32, -s * .4, -s * .01, { rot: Math.sin(t * 7 + p) * .35 });
  put(c, TOY.FISH(v), s, 0, 0);
  c.restore();
}
/* a picture drawn to cover the stage, its bottom edge on the stage's bottom edge */
function coverBottom(c, im, w, h) { const k = Math.max(w / im.naturalWidth, h / im.naturalHeight), dw = im.naturalWidth * k, dh = im.naturalHeight * k; c.drawImage(im, (w - dw) / 2, h - dh, dw, dh); }
"""

EDITS = [
    # ---- badge and hint: the emoji gets a wrapper so an icon can stand in for it (same text, same element)
    ('<button id="badge" type="button" aria-label="Current trick, tap for a surprise">\u2728 Flying Words</button>',
     '<button id="badge" type="button" aria-label="Current trick, tap for a surprise"><span class="bpi" data-e="\u2728"><span class="eg">\u2728</span></span> Flying Words</button>'),
    ('<div id="hint" hidden>\U0001F447 Type a word and press <b>GO!</b></div>',
     '<div id="hint" hidden><span class="bpi" data-e="\U0001F447"><span class="eg">\U0001F447</span></span> Type a word and press <b>GO!</b></div>'),
    ("s.dataset.k = kind; s.textContent = emoji + '\\u00a0' + name; return s;",
     "s.dataset.k = kind;\n  /* DESIGN TEST: the emoji in its own wrapper, so an icon can stand in for it; the text is the same */\n"
     "  const i = document.createElement('span'), g = document.createElement('span'); i.className = 'bpi'; i.dataset.e = emoji; g.className = 'eg'; g.textContent = emoji; i.append(g);\n"
     "  s.append(i, '\\u00a0' + name); return s;"),
    # ---- the word's hue comes from the scene's palette (same random number drawn, so nothing else shifts)
    ("function build(text, combo) {\n  const units = split(text), reduced = isReduced(), rng = mulberry32(combo.seed);\n  const h = Math.floor(rng() * 360);",
     "/* DESIGN TEST: a scene with a palette gives the word one of its hues; the same random number picks it */\n"
     "const SCENE_HUES = { sea: [8, 26, 46, 334] };\n"
     "const sceneHue = (h) => { const p = SCENE_HUES[state.scene]; return p ? p[Math.floor(h / 360 * p.length)] : h; };\n"
     "function build(text, combo) {\n  const units = split(text), reduced = isReduced(), rng = mulberry32(combo.seed);\n  const h = sceneHue(Math.floor(rng() * 360));"),
    # ---- the sea scene's painting
    ("defScene({ id: 'sea', name: 'Under the Sea', emoji: '🐠',", TOY_JS + "defScene({ id: 'sea', name: 'Under the Sea', emoji: '🐠',"),
    ("col: r.pick([['#5fe08f', '#1f9e5a'], ['#8be06a', '#3f9e2a'], ['#3fd1a8', '#13806a']]) })),",
     "col: r.pick([['#8fd9a4', '#3f9a6a'], ['#aed98a', '#5f9a45'], ['#7fd3bd', '#2f8a78']]) })),"),
    ("    still(c, 'sea:back', w, h, (c) => vfill(c, w, h, [[0, '#5fe6f4'], [.45, '#22a0da'], [1, '#124a8c']]));",
     "    const back = toyPic('2d/sea/backplate.webp');\n"
     "    still(c, 'sea:back' + (toyReady(back) ? '~toy' : ''), w, h, (c) => (toyReady(back) ? coverBottom(c, back, w, h) : vfill(c, w, h, [[0, '#5fe6f4'], [.45, '#22a0da'], [1, '#124a8c']])));"),
    ("rgr.addColorStop(0, 'rgba(255, 255, 255, .22)');", "rgr.addColorStop(0, 'rgba(255, 255, 255, .13)');"),
    ("    still(c, 'sea:floor', w, h, (c) => {\n      hill(c, w, h, .9, .025, 3, .5, '#ffe7b3', '#f0c784', 'rgba(255, 255, 255, .5)');\n      c.fillStyle = 'rgba(200, 150, 80, .25)'; for (let k = 0; k < 14; k++) { c.beginPath(); c.ellipse((k * .073 + .03) * w, h * (.94 + (k % 3) * .02), u * .02, u * .004, 0, 0, TAU); c.fill(); }\n      put(c, CORAL('pink'), u * .3, w * .1, edgeY(sand, w * .1) + u * .02); put(c, CORAL('orange'), u * .22, w * .2, edgeY(sand, w * .2) + u * .02);\n      put(c, CORAL('purple'), u * .26, w * .9, edgeY(sand, w * .9) + u * .02);\n      put(c, STARFISH('orange'), u * .09, w * .32, edgeY(sand, w * .32) + u * .03, { rot: .2 }); put(c, STARFISH('pink'), u * .07, w * .74, edgeY(sand, w * .74) + u * .035, { rot: -.3 });\n      put(c, SHELL, u * .06, w * .58, edgeY(sand, w * .58) + u * .03);\n    });",
     "    const grain = toyPic('2d/sea/sand-tile.webp'), floorReady = toyReady(grain) && ['coral-pink', 'coral-orange', 'coral-purple', 'starfish-orange', 'starfish-pink', 'shell'].every((n) => toyReady(toyPic('2d/sea/' + n + '.webp')));\n"
     "    still(c, 'sea:floor' + (floorReady ? '~toy' : ''), w, h, (c) => {\n"
     "      hill(c, w, h, .9, .025, 3, .5, '#f6e2b8', '#e2c48e', null);\n"
     "      if (toyReady(grain)) { const pat = c.createPattern(grain, 'repeat'), k = u * .4 / grain.naturalWidth; try { pat.setTransform(new DOMMatrix([k, 0, 0, k, 0, 0])); } catch (e) { /* ignore */ }\n"
     "        c.save(); c.beginPath(); c.moveTo(0, h); for (const p of sand) c.lineTo(p[0], p[1]); c.lineTo(w, h); c.closePath(); c.clip(); c.fillStyle = pat; c.fillRect(0, 0, w, h);\n"
     "        c.fillStyle = lg(c, 0, h * .87, 0, h, [[0, 'rgba(255, 255, 255, .18)'], [1, 'rgba(120, 80, 30, .16)']]); c.fillRect(0, 0, w, h); c.restore(); }\n"
     "      c.strokeStyle = 'rgba(27, 27, 58, .35)'; c.lineWidth = Math.max(1, u * .004); c.beginPath(); sand.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke();\n"
     "      put(c, TOY.CORAL('pink'), u * .3, w * .1, edgeY(sand, w * .1) + u * .02); put(c, TOY.CORAL('orange'), u * .22, w * .2, edgeY(sand, w * .2) + u * .02);\n"
     "      put(c, TOY.CORAL('purple'), u * .26, w * .9, edgeY(sand, w * .9) + u * .02);\n"
     "      put(c, TOY.STARFISH('orange'), u * .09, w * .32, edgeY(sand, w * .32) + u * .03, { rot: .2 }); put(c, TOY.STARFISH('pink'), u * .07, w * .74, edgeY(sand, w * .74) + u * .035, { rot: -.3 });\n"
     "      put(c, TOY.SHELL, u * .06, w * .58, edgeY(sand, w * .58) + u * .03);\n"
     "    });"),
    ("      c.fill();\n    }\n    const cx = w * (.5 + .16 * Math.sin(t * .35));",
     "      c.closePath(); c.fill(); c.strokeStyle = 'rgba(27, 27, 58, .5)'; c.lineWidth = Math.max(1, u * .0035); c.lineJoin = 'round'; c.stroke();\n    }\n    const cx = w * (.5 + .16 * Math.sin(t * .35));"),
    ("    put(c, CRAB, u * .12, cx,", "    put(c, TOY.CRAB, u * .12, cx,"),
    ("    for (const f of D.fish) fish(c,", "    for (const f of D.fish) toyFish(c,"),
    ("    c.strokeStyle = 'rgba(255, 170, 230, .7)'; c.lineWidth = Math.max(1, u * .006);\n    for (let k = 0; k < 5; k++) { const x0 = jx + (k - 2) * u * .022; c.beginPath(); c.moveTo(x0, jy + u * .03); for (let q = 1; q <= 6; q++) c.lineTo(x0 + Math.sin(t * 3 + q + k) * u * .01, jy + u * .03 + q * u * .022); c.stroke(); }\n    put(c, JELLY, u * .12, jx, jy, { sx: pulse, sy: 1 / pulse });",
     "    c.lineJoin = 'round';\n"
     "    for (const [col, lw] of [['rgba(27, 27, 58, .55)', u * .012], ['#f6b8dc', u * .0075]]) { c.strokeStyle = col; c.lineWidth = Math.max(1, lw);\n"
     "    for (let k = 0; k < 5; k++) { const x0 = jx + (k - 2) * u * .022; c.beginPath(); c.moveTo(x0, jy + u * .03); for (let q = 1; q <= 6; q++) c.lineTo(x0 + Math.sin(t * 3 + q + k) * u * .01, jy + u * .03 + q * u * .022); c.stroke(); } }\n"
     "    put(c, TOY.JELLY, u * .12, jx, jy, { sx: pulse, sy: 1 / pulse });"),
    ("      put(c, BUBBLE, r * 2, x, y);\n    }\n  } });\ndefScene({ id: 'rainbow'",
     "      put(c, TOY.BUBBLE, r * 2, x, y);\n    }\n  } });\ndefScene({ id: 'rainbow'"),
]


def main():
    s = open(SRC, encoding='utf-8', newline='').read()
    assert s.count('</head>') == 1
    nl = '\r\n' if '\r\n' in s else '\n'  # keep the file's own line endings
    s = s.replace('</head>', css(s).replace('\n', nl), 1)  # the icon, logo and layering styles, last in the head
    for old, new in EDITS:
        old, new = old.replace('\n', nl), new.replace('\n', nl)
        n = s.count(old)
        if n != 1:
            sys.exit(f'expected one match, found {n}: {old[:90]!r}')
        s = s.replace(old, new)
    dst = DST
    if '--apply' in sys.argv:  # the approved look into the game itself (once: afterwards index.html no longer matches)
        old = 'const SCENE_HUES = { sea: [8, 26, 46, 334] };'
        if s.count(old) != 1:
            sys.exit('sea palette not found')
        s = s.replace(old, 'const SCENE_HUES = { sea: [56, 80, 90] };')  # lemon, lime, green: DESIGN.md condition 1 (a)
        s = s.replace('DESIGN TEST (Toy Box)', 'Toy Box').replace('DESIGN TEST', 'Toy Box')
        dst = SRC
    open(dst, 'w', encoding='utf-8', newline='').write(s)
    print('wrote', dst, len(s.encode('utf-8')), 'bytes')


main()
