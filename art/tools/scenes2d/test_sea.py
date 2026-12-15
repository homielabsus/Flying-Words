"""Design test (Under the Sea screen only): the logo mascot mark and the own icons
that replace the device emoji visible on that screen. Not wired into index.html.

Render: blender -b --factory-startup -P art/tools/render_2d.py -- test_sea
Writes art/test/mascot.webp and art/test/icons/*.webp. render_2d.py also rewrites
art/manifest.json; restore it afterwards (git checkout -- art/manifest.json),
because these test files are not part of the art set yet."""
import math
import fw
from fw import Path, Paint, toy
from scenes2d.kit import eyes, dot_eye, tube, curve, part, sprite, on, blobs

SCENE = 'test'
INK, SUN, PINK, PURPLE = fw.INK, '#ffd23f', '#ff7ac6', '#8b5cf6'
SKY, LEAF, RED, ORANGE = '#2fb8ff', '#3ddc4c', '#ff5a6e', '#ff8a3c'
WHITE, LILAC, GREY = '#fbfaff', '#d9d3f2', '#b9b6d6'


# ---- small path helpers (sprite box units: x right, y down) ----
def poly(pts):
    p = Path().M(*pts[0])
    for q in pts[1:]:
        p.L(*q)
    return p.Z()


def disc(x, y, r, ry=None):
    return Path().ellipse(x, y, r, r if ry is None else ry)


def rrect(x0, y0, x1, y1, r):
    return (Path().M(x0 + r, y0).L(x1 - r, y0).Q(x1, y0, x1, y0 + r).L(x1, y1 - r)
            .Q(x1, y1, x1 - r, y1).L(x0 + r, y1).Q(x0, y1, x0, y1 - r).L(x0, y0 + r)
            .Q(x0, y0, x0 + r, y0).Z())


def star_pts(cx, cy, R, r, n=5, a0=-90):
    out = []
    for k in range(n * 2):
        a = math.radians(a0 + k * 180 / n)
        rr = R if k % 2 == 0 else r
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return out


def piece(name, path, color, coll, layer=0.0, puff=.6, decal=None, rough=.4, coat=.35):
    mat = toy(name + '-m', color, rough=rough, coat=coat, image=decal)
    return part(name, path, None, 1.0, coll, layer=layer, puff=puff, mat=mat)


def gloss(P, x, y, rx, ry, a=.45):
    P.fill(Path().ellipse(x, y, rx, ry), '#ffffff', a, soft=.06)


def icon(key, build, **kw):
    s = sprite(SCENE, 'ICON', key, 1.0, build, px=128, **kw)
    s['file'] = f'test/icons/{key}.webp'
    return s


# ---- the mascot: a round "word-bird" logo mark ----
def mascot(coll):
    P = Paint(1024, 1.0, bg=SUN)
    P.fill(disc(.5, .7, .2, .15), '#fff1b8', .9, soft=.08)
    for x in (.33, .67):
        P.fill(disc(x, .61, .055, .034), '#ff5f9a', .55)
    gloss(P, .4, .38, .1, .06, .4)
    body = piece('mascot-body', disc(.5, .56, .3, .29), SUN, coll, puff=.72,
                 decal=P.image('mascot-decal'), rough=.36, coat=.5)
    def wing(m):  # rounded wing with three scalloped feather tips; m mirrors it
        X = (lambda x: x) if m > 0 else (lambda x: 1 - x)
        return (Path().M(X(.32), .64).C(X(.2), .66, X(.06), .6, X(.02), .48)
                .Q(X(-.02), .425, X(.03), .37).Q(X(.015), .29, X(.07), .27)
                .Q(X(.096), .192, X(.15), .2).C(X(.22), .22, X(.3), .3, X(.33), .4).Z())
    W = Paint(512, 1.0, bg=PURPLE)
    gloss(W, .14, .3, .05, .03, .35)
    gloss(W, .86, .3, .05, .03, .35)
    wing_d = W.image('mascot-wing')
    piece('mascot-wingL', wing(1), PURPLE, coll, layer=.06, puff=.4, decal=wing_d)
    piece('mascot-wingR', wing(-1), PURPLE, coll, layer=.06, puff=.4, decal=wing_d)
    tuft = Path().M(.5, .31).C(.44, .2, .5, .1, .61, .1).C(.59, .19, .57, .27, .5, .31).Z()
    piece('mascot-tuft', tuft, PURPLE, coll, layer=.03, puff=.45)
    for x in (.42, .58):
        piece(f'mascot-foot{x}', disc(x, .86, .065, .038), ORANGE, coll, layer=.03, puff=.45)
    eyes(body, .5, .5, .085, coll, r=.062)
    beak = Path().M(.455, .6).Q(.5, .565, .545, .6).Q(.5, .665, .455, .6).Z()
    piece('mascot-beak', beak, ORANGE, coll, layer=on(body, .5, .6), puff=.45)


# ---- icons ----
def i_dice(coll):
    P = Paint(512, 1.0, bg=WHITE)
    for x, y in ((.3, .3), (.7, .3), (.5, .5), (.3, .7), (.7, .7)):
        P.fill(disc(x, y, .075), PURPLE if (x, y) != (.5, .5) else PINK, 1)
    gloss(P, .3, .2, .12, .05)
    piece('dice', rrect(.12, .12, .88, .88, .2), WHITE, coll, puff=.45, decal=P.image('dice-d'))


def i_rocket(coll):
    P = Paint(512, 1.0, bg=WHITE)
    P.fill(Path().M(.5, .06).C(.6, .12, .66, .22, .68, .3).L(.32, .3).C(.34, .22, .4, .12, .5, .06).Z(), RED, 1)
    gloss(P, .42, .4, .04, .12, .35)
    body = Path().M(.5, .06).C(.74, .22, .72, .58, .63, .74).L(.37, .74).C(.28, .58, .26, .22, .5, .06).Z()
    b = piece('rocket-body', body, WHITE, coll, puff=.6, decal=P.image('rocket-d'))
    for d in (-1, 1):
        fin = poly([(.5 + d * .12, .5), (.5 + d * .26, .7), (.5 + d * .25, .84), (.5 + d * .1, .72)])
        piece(f'rocket-fin{d}', fin, RED, coll, layer=.05, puff=.4)
    piece('rocket-flame', Path().M(.4, .74).Q(.5, 1.02, .6, .74).Z(), ORANGE, coll, layer=.08, puff=.4, rough=.6)
    piece('rocket-window', disc(.5, .4, .1), SKY, coll, layer=on(b, .5, .4), puff=.35, rough=.2, coat=.8)


def i_ball(coll):
    P = Paint(512, 1.0, bg=ORANGE)
    c = '#8a3a12'
    P.stroke(Path().M(.5, .1).L(.5, .9), .025, c, closed=False)
    P.stroke(Path().M(.1, .5).L(.9, .5), .025, c, closed=False)
    P.stroke(Path().M(.22, .2).Q(.42, .5, .22, .8), .025, c, closed=False)
    P.stroke(Path().M(.78, .2).Q(.58, .5, .78, .8), .025, c, closed=False)
    gloss(P, .36, .28, .1, .06)
    piece('ball', disc(.5, .5, .39), ORANGE, coll, puff=.75, decal=P.image('ball-d'))


def i_magnifier(coll):
    piece('mag-handle', tube([(.62, .62), (.88, .88)], .11, .1), PURPLE, coll, layer=.04, puff=.5)
    P = Paint(256, 1.0, bg='#bfeaff')
    gloss(P, .32, .3, .1, .07, .6)
    piece('mag-glass', disc(.42, .42, .27), '#bfeaff', coll, puff=.3, decal=P.image('mag-d'), rough=.15, coat=.9)
    ring = [(.42 + .29 * math.cos(a / 40 * math.tau), .42 + .29 * math.sin(a / 40 * math.tau)) for a in range(41)]
    piece('mag-ring', tube(ring, .07), '#5b5fd6', coll, layer=-.01, puff=.5)


def i_spiral(coll):
    P = Paint(512, 1.0, bg=SKY)
    pts = [(.5 + .03 * t * math.cos(t), .5 + .03 * t * math.sin(t)) for t in [i / 8 for i in range(0, 108)]]
    p = Path().M(*pts[0])
    for q in pts[1:]:
        p.L(*q)
    P.stroke(p, .06, WHITE, closed=False)
    gloss(P, .34, .26, .1, .05)
    piece('spiral', disc(.5, .5, .39), SKY, coll, puff=.55, decal=P.image('spiral-d'))


def i_wand(coll):
    piece('wand-stick', tube([(.18, .86), (.58, .44)], .07), PURPLE, coll, layer=.03, puff=.5)
    piece('wand-star', poly(star_pts(.66, .34, .26, .12)), SUN, coll, puff=.5)
    for x, y, s in ((.2, .26, .07), (.86, .72, .055)):
        piece(f'wand-sp{x}', poly(star_pts(x, y, s, s * .35, 4, -90)), PINK, coll, puff=.4)


def i_balloon(coll):
    piece('balloon-string', tube(curve((.5, .78), (.4, .86), (.56, .95)), .025), GREY, coll, layer=.05, puff=.3)
    piece('balloon-knot', poly([(.5, .72), (.56, .82), (.44, .82)]), RED, coll, layer=.02, puff=.4)
    P = Paint(512, 1.0, bg=RED)
    gloss(P, .38, .26, .07, .12, .55)
    piece('balloon', Path().M(.5, .76).C(.2, .62, .16, .08, .5, .08).C(.84, .08, .8, .62, .5, .76).Z(),
          RED, coll, puff=.7, decal=P.image('balloon-d'), rough=.25, coat=.7)


def i_sprout(coll):
    piece('sprout-soil', disc(.5, .84, .3, .1), '#a8744a', coll, layer=.02, puff=.4)
    piece('sprout-stem', tube(curve((.5, .84), (.48, .6), (.5, .42)), .06, .05), '#2fae4a', coll, layer=.01, puff=.45)
    piece('sprout-leafL', Path().M(.49, .46).C(.36, .26, .16, .3, .1, .4).C(.2, .54, .4, .56, .49, .46).Z(), LEAF, coll, puff=.4)
    piece('sprout-leafR', Path().M(.51, .4).C(.6, .16, .82, .12, .92, .2).C(.86, .36, .66, .5, .51, .4).Z(), LEAF, coll, puff=.4)


def i_sign(coll):
    piece('sign-stick', rrect(.45, .45, .55, .94, .04), '#c58a52', coll, layer=.04, puff=.45)
    P = Paint(512, 1.0, bg='#fff3d6')
    for y in (.28, .38, .48):
        P.stroke(Path().M(.26, y).L(.74 - (y - .28) * .6, y), .03, '#c9b48a', closed=False)
    piece('sign-board', rrect(.12, .14, .88, .6, .08), '#fff3d6', coll, puff=.35, decal=P.image('sign-d'))


def i_keyboard(coll):
    P = Paint(512, 1.0, bg=LILAC)
    for r, y in enumerate((.38, .5, .62)):
        for k in range(6 - (r == 2) * 2):
            x = .2 + k * .12 + (r == 2) * .12
            P.fill(rrect(x - .045, y - .04, x + .045, y + .04, .015), WHITE, 1)
    P.fill(rrect(.32, .66, .68, .72, .02), WHITE, 1)
    piece('keyboard', rrect(.08, .26, .92, .78, .1), LILAC, coll, puff=.35, decal=P.image('kb-d'))


def i_rain(coll):
    for k, x in enumerate((.3, .5, .7)):
        piece(f'rain-drop{k}', Path().M(x, .66).Q(x + .07, .8, x, .84).Q(x - .07, .8, x, .66).Z(), SKY, coll, layer=.04, puff=.5)
    cloud = blobs([(.3, .44, .15), (.5, .34, .2), (.7, .44, .15), (.5, .5, .16)], .5, .45)
    piece('rain-cloud', cloud, '#eef0fb', coll, puff=.55)


def i_kangaroo(coll):
    tan = '#d9a066'
    piece('roo-tail', tube(curve((.4, .7), (.2, .78), (.06, .92)), .09, .04), tan, coll, layer=.04, puff=.45)
    piece('roo-foot', Path().M(.42, .72).L(.74, .88).Q(.78, .94, .7, .94).L(.4, .9).Z(), tan, coll, layer=.03, puff=.4)
    piece('roo-ear', Path().M(.64, .24).Q(.62, .04, .7, .06).Q(.74, .14, .7, .26).Z(), tan, coll, layer=.02, puff=.4)
    body = blobs([(.48, .6, .2), (.56, .42, .12), (.68, .3, .12), (.8, .34, .07)], .55, .45)
    b = piece('roo-body', body, tan, coll, puff=.6)
    piece('roo-arm', tube([(.62, .52), (.7, .6)], .05), '#c88d55', coll, layer=on(b, .64, .54), puff=.35)
    dot_eye('roo-eye', b, .72, .28, .035, coll)


def i_tornado(coll):
    rows = [(.5, .2, .36), (.52, .34, .29), (.5, .48, .22), (.47, .62, .15), (.46, .75, .09), (.48, .86, .04)]
    for k, (x, y, w) in enumerate(rows):
        piece(f'torn{k}', tube([(x - w, y), (x + w, y)], .14 - k * .012), GREY, coll, layer=k * .01, puff=.5)


def i_snake(coll):
    pts = curve((.12, .82), (.6, .98), (.3, .48), (.62, .4), n=40)
    piece('snake-body', tube(pts, .08, .1), LEAF, coll, puff=.55)
    head = disc(.7, .34, .15, .12)
    h = piece('snake-head', head, LEAF, coll, layer=-.01, puff=.55)
    piece('snake-tongue', poly([(.84, .4), (.97, .44), (.93, .4), (.97, .36)]), RED, coll, layer=.03, puff=.2)
    eyes(h, .7, .3, .05, coll, r=.04)


def i_magnet(coll):
    u = curve((.26, .3), (.26, .86), (.74, .86), (.74, .3), n=40)
    piece('magnet-u', tube(u, .19), RED, coll, puff=.5)
    for x in (.26, .74):
        piece(f'magnet-tip{x}', rrect(x - .095, .1, x + .095, .3, .03), '#dfe2ef', coll, puff=.45, rough=.25, coat=.6)


def i_palette(coll):
    P = Paint(512, 1.0, bg='#ffe7c2')
    for (x, y), c in zip(((.3, .34), (.5, .24), (.7, .32), (.74, .54)), (RED, SUN, SKY, LEAF)):
        P.fill(disc(x, y, .075), c, 1)
    P.fill(disc(.4, .66, .08), '#e3c49a', 1)
    gloss(P, .3, .2, .12, .04, .4)
    piece('palette', Path().M(.5, .1).C(.92, .1, .96, .56, .78, .74).C(.66, .86, .62, .66, .52, .8)
          .C(.36, .96, .06, .84, .06, .5).C(.06, .24, .24, .1, .5, .1).Z(), '#ffe7c2', coll, puff=.35,
          decal=P.image('pal-d'))


def i_clapper(coll):
    P = Paint(512, 1.0, bg='#3a3560')
    P.stroke(Path().M(.2, .55).L(.8, .55), .03, WHITE, closed=False)
    P.stroke(Path().M(.2, .7).L(.6, .7), .03, WHITE, closed=False)
    piece('clap-board', rrect(.12, .38, .88, .88, .07), '#3a3560', coll, puff=.35, decal=P.image('clap-d'))
    T = Paint(512, 1.0, bg=WHITE)
    for k in range(4):
        x = .14 + k * .2
        T.fill(poly([(x, .1), (x + .1, .1), (x + .02, .4), (x - .08, .4)]), '#3a3560', 1)
    piece('clap-top', poly([(.1, .3), (.86, .1), (.9, .22), (.14, .42)]), WHITE, coll, layer=-.02, puff=.3,
          decal=T.image('clap-t'))


def i_landscape(coll):
    P = Paint(512, 1.0, bg='#9fdcff')
    P.fill(disc(.7, .32, .09), SUN, 1)
    P.fill(Path().M(.1, .78).Q(.3, .44, .52, .78).Z(), '#6ccf6a', 1)
    P.fill(Path().M(.36, .8).Q(.62, .5, .92, .8).Z(), '#3fb35a', 1)
    P.fill(Path().M(.1, .74).L(.9, .74).L(.9, .9).L(.1, .9).Z(), '#3fb35a', 1)
    fr = piece('land-frame', rrect(.08, .12, .92, .88, .1), '#e0a86a', coll, puff=.3)
    piece('land-pic', rrect(.15, .19, .85, .81, .05), '#9fdcff', coll, layer=on(fr, .5, .5), puff=.08,
          decal=P.image('land-d'))


def i_smiley(coll):
    P = Paint(512, 1.0, bg=SUN)
    P.stroke(Path().M(.32, .6).Q(.5, .8, .68, .6), .045, INK, closed=False)
    for x in (.27, .73):
        P.fill(disc(x, .6, .07, .045), '#ff5f9a', .55)
    gloss(P, .36, .24, .12, .06)
    f = piece('smiley', disc(.5, .5, .4), SUN, coll, puff=.6, decal=P.image('smile-d'))
    for x in (.38, .62):
        dot_eye(f'smile-eye{x}', f, x, .42, .055, coll)


def i_sliders(coll):
    P = Paint(512, 1.0, bg=LILAC)
    for x in (.3, .5, .7):
        P.fill(rrect(x - .025, .22, x + .025, .78, .02), '#8f86c2', 1)
    pnl = piece('sl-panel', rrect(.1, .1, .9, .9, .14), LILAC, coll, layer=.02, puff=.3, decal=P.image('sl-d'))
    for x, y, c in ((.3, .38, PINK), (.5, .64, SUN), (.7, .46, SKY)):
        piece(f'sl-knob{x}', disc(x, y, .085), c, coll, layer=on(pnl, x, y), puff=.5)


def i_camera(coll):
    piece('cam-bump', rrect(.3, .18, .56, .36, .05), '#3a3560', coll, layer=.03, puff=.35)
    b = piece('cam-body', rrect(.08, .3, .92, .84, .12), '#5a5486', coll, puff=.4)
    piece('cam-ring', disc(.52, .57, .21), '#dfe2ef', coll, layer=on(b, .52, .57), puff=.35, rough=.25)
    P = Paint(256, 1.0, bg='#3b8fe0')
    gloss(P, .44, .48, .05, .035, .7)
    piece('cam-lens', disc(.52, .57, .14), '#3b8fe0', coll, layer=on(b, .52, .57) - .03, puff=.4, decal=P.image('lens-d'),
          rough=.12, coat=.9)
    piece('cam-flash', rrect(.72, .38, .84, .46, .03), SUN, coll, layer=on(b, .78, .42), puff=.25)


def i_play(coll):
    P = Paint(256, 1.0, bg=SKY)
    gloss(P, .3, .3, .06, .1, .4)
    piece('play', Path().M(.22, .16).Q(.22, .08, .3, .12).L(.84, .44).Q(.9, .5, .84, .56).L(.3, .88)
          .Q(.22, .92, .22, .84).Z(), SKY, coll, puff=.5, decal=P.image('play-d'))


def i_pause(coll):
    for x in (.3, .7):
        piece(f'pause{x}', rrect(x - .12, .16, x + .12, .84, .07), SKY, coll, puff=.45)


def i_arrow(coll):
    piece('arrow-shaft', tube([(.12, .5), (.62, .5)], .14), SKY, coll, layer=.02, puff=.45)
    piece('arrow-head', Path().M(.56, .24).Q(.6, .2, .64, .23).L(.9, .45).Q(.95, .5, .9, .55).L(.64, .77)
          .Q(.6, .8, .56, .76).Z(), SKY, coll, puff=.5)


def i_shuffle(coll):
    a = curve((.1, .28), (.5, .28), (.5, .72), (.78, .72), n=30)
    b = curve((.1, .72), (.5, .72), (.5, .28), (.78, .28), n=30)
    piece('shuf-a', tube(a, .09), PINK, coll, layer=.03, puff=.45)
    piece('shuf-b', tube(b, .09), SKY, coll, puff=.45)
    piece('shuf-ha', poly([(.74, .58), (.94, .72), (.74, .86)]), PINK, coll, layer=.03, puff=.45)
    piece('shuf-hb', poly([(.74, .14), (.94, .28), (.74, .42)]), SKY, coll, puff=.45)


def i_stopwatch(coll):
    piece('sw-button', rrect(.43, .06, .57, .2, .03), RED, coll, layer=.03, puff=.4)
    P = Paint(512, 1.0, bg=WHITE)
    P.stroke(Path().M(.5, .56).L(.5, .36), .04, INK, closed=False)
    P.stroke(Path().M(.5, .56).L(.64, .62), .04, INK, closed=False)
    P.fill(disc(.5, .56, .03), INK, 1)
    gloss(P, .38, .38, .08, .04)
    case = piece('sw-case', disc(.5, .56, .37), SKY, coll, layer=.02, puff=.5)
    piece('sw-face', disc(.5, .56, .28), WHITE, coll, layer=on(case, .5, .56), puff=.3, decal=P.image('sw-d'))


def i_speaker_off(coll):
    piece('spk', Path().M(.1, .38).L(.28, .38).L(.5, .18).L(.5, .82).L(.28, .62).L(.1, .62).Z(), '#8f86c2', coll, puff=.4)
    piece('spk-x1', tube([(.62, .36), (.88, .64)], .08), RED, coll, puff=.4)
    piece('spk-x2', tube([(.62, .64), (.88, .36)], .08), RED, coll, layer=-.01, puff=.4)


def i_speaker_on(coll):
    piece('spk', Path().M(.08, .38).L(.26, .38).L(.48, .18).L(.48, .82).L(.26, .62).L(.08, .62).Z(), '#8f86c2', coll, puff=.4)
    for k, r in enumerate((.16, .3)):
        arc = [(.5 + r * math.cos(a), .5 + r * math.sin(a)) for a in [(-.9 + i * .1) for i in range(19)]]
        piece(f'spk-w{k}', tube(arc, .07), SKY, coll, puff=.4)


def i_turtle(coll):
    lg = '#8fd46e'
    for x in (.28, .66):
        piece(f'tt-leg{x}', rrect(x - .06, .6, x + .06, .78, .05), lg, coll, layer=.03, puff=.4)
    piece('tt-tail', poly([(.14, .6), (.04, .66), (.16, .66)]), lg, coll, layer=.04, puff=.3)
    h = piece('tt-head', disc(.84, .5, .12, .1), lg, coll, layer=.02, puff=.5)
    dot_eye('tt-eye', h, .87, .46, .03, coll)
    P = Paint(512, 1.0, bg='#3fae5a')
    for x, y in ((.32, .46), (.5, .38), (.68, .46), (.42, .56), (.58, .56)):
        P.fill(disc(x, y, .06, .05), '#2b8a47', 1)
    gloss(P, .36, .32, .1, .04)
    piece('tt-shell', Path().M(.12, .62).C(.14, .2, .8, .2, .82, .62).Z(), '#3fae5a', coll, puff=.6, decal=P.image('tt-d'))


def i_star(coll):
    P = Paint(256, 1.0, bg=SUN)
    gloss(P, .4, .32, .06, .1, .45)
    piece('star', poly(star_pts(.5, .54, .44, .2)), SUN, coll, puff=.55, decal=P.image('star-d'))


def i_sparkle(coll):  # the badge's resting mark (was the sparkles emoji)
    for name, (cx, cy, R, col, lay) in {'big': (.42, .5, .36, SUN, 0), 'small1': (.78, .24, .15, PINK, .02),
                                        'small2': (.8, .76, .12, SKY, .02)}.items():
        piece('spark-' + name, poly(star_pts(cx, cy, R, R * .3, n=4)), col, coll, layer=lay, puff=.5)


def i_point(coll):  # a hand pointing down (was the pointing-down emoji in the hint)
    HAND = '#ffc83d'
    P = Paint(512, 1.0, bg=HAND)
    gloss(P, .36, .2, .07, .06, .4)
    piece('palm', rrect(.24, .06, .8, .52, .2), HAND, coll, layer=.03, puff=.45, decal=P.image('palm-d'))
    for k, x in enumerate((.56, .67, .77)):  # the three curled fingers' knuckles
        piece(f'knuckle{k}', Path().ellipse(x, .52, .065, .075), HAND, coll, layer=.015, puff=.45)
    piece('thumb', Path().ellipse(.22, .32, .075, .13), HAND, coll, layer=.01, puff=.45)
    piece('finger', tube([(.42, .4), (.42, .86)], .15), HAND, coll, puff=.5)


def i_brick(coll):  # Chunky 3D's badge mark (was the brick emoji)
    BR = '#e8643c'
    P = Paint(512, 1.0, bg=BR)
    for y in (.38, .56):
        P.stroke(Path().M(.12, y).L(.88, y), .028, '#f6dcc8', 1, closed=False)
    for x, y0, y1 in ((.5, .2, .38), (.32, .38, .56), (.68, .38, .56), (.5, .56, .74)):
        P.stroke(Path().M(x, y0).L(x, y1), .028, '#f6dcc8', 1, closed=False)
    gloss(P, .26, .27, .07, .04, .4)
    piece('brick', rrect(.1, .2, .9, .78, .08), BR, coll, puff=.35, decal=P.image('brick-d'))


def sprites():
    out = [dict(sprite(SCENE, 'MASCOT', 'mascot', 1.0, mascot, px=512), file='test/mascot.webp')]
    for key, fn in (('dice', i_dice), ('rocket', i_rocket), ('ball', i_ball), ('magnifier', i_magnifier),
                    ('spiral', i_spiral), ('wand', i_wand), ('balloon', i_balloon), ('sprout', i_sprout),
                    ('sign', i_sign), ('keyboard', i_keyboard), ('rain', i_rain), ('kangaroo', i_kangaroo),
                    ('tornado', i_tornado), ('snake', i_snake), ('magnet', i_magnet), ('palette', i_palette),
                    ('clapper', i_clapper), ('landscape', i_landscape), ('smiley', i_smiley),
                    ('sliders', i_sliders), ('camera', i_camera), ('play', i_play), ('pause', i_pause), ('arrow', i_arrow), ('shuffle', i_shuffle),
                    ('stopwatch', i_stopwatch), ('speaker-off', i_speaker_off), ('speaker-on', i_speaker_on), ('turtle', i_turtle),
                    ('star', i_star), ('sparkle', i_sparkle), ('point', i_point), ('brick', i_brick)):
        out.append(icon(key, fn))
    return out
