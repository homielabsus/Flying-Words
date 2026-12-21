"""The rest of the own-icon set (DESIGN.md condition 2): every device emoji the game's UI still shows.
Same helpers, palette, light, outline and size as the approved test icons in test_sea.py.

Render: blender -b --factory-startup -P art/tools/render_2d.py -- ui_icons [names...]
Writes art/ui/icons/*.webp. render_2d.py also rewrites art/manifest.json; restore it afterwards
(git checkout -- art/manifest.json): UI icons are not part of the manifest."""
import math
from fw import Path, Paint
from scenes2d.kit import dot_eye, tube, curve, on
from scenes2d.test_sea import (poly, disc, rrect, star_pts, piece, gloss, icon,
                               INK, SUN, PINK, PURPLE, SKY, LEAF, RED, ORANGE, WHITE, LILAC, GREY)

GOLD, BROWN, TAN, DARK, MINT = '#ffc83d', '#8a5a3c', '#f2c58f', '#3a3560', '#7fe0c9'
CHEEK = '#ff5f9a'


def ring(cx, cy, r, n=48, a0=0.0, a1=360.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def ring_piece(name, cx, cy, r, w, color, coll, **kw):
    """A closed ring as two half-ring tubes: one closed tube would be filled in by the inflate modeller."""
    for k, (a0, a1) in enumerate(((-90, 90), (90, 270))):
        piece(f'{name}{k}', tube(ring(cx, cy, r, 24, a0, a1), w), color, coll, **kw)


def face(P, x, y, s, mouth='smile', cheeks=True):
    """A face decal (mouth and blush) in the smiley's style; eyes are added as dot_eye spheres."""
    if mouth == 'smile':
        P.stroke(Path().M(x - .18 * s, y + .1 * s).Q(x, y + .3 * s, x + .18 * s, y + .1 * s), .045 * s, INK, closed=False)
    elif mouth == 'frown':
        P.stroke(Path().M(x - .16 * s, y + .24 * s).Q(x, y + .08 * s, x + .16 * s, y + .24 * s), .045 * s, INK, closed=False)
    elif mouth == 'o':
        P.fill(disc(x, y + .17 * s, .07 * s, .09 * s), INK, 1)
    elif mouth == 'wobble':
        p = Path().M(x - .2 * s, y + .17 * s)
        for k in range(1, 9):
            p.L(x - .2 * s + k * .05 * s, y + .17 * s + (.035 if k % 2 else -.035) * s)
        P.stroke(p, .04 * s, INK, closed=False)
    if cheeks:
        for d in (-1, 1):
            P.fill(disc(x + d * .23 * s, y + .12 * s, .07 * s, .045 * s), CHEEK, .55)


def two_eyes(body, x, y, gap, r, coll, name):
    for d in (-1, 1):
        dot_eye(f'{name}-eye{d}', body, x + d * gap, y, r, coll)


def arrow_path(pts, w, head):
    """A thick arrow along a polyline: the shaft as a tube, the head as a triangle at the end."""
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    bx, by = x1 - ux * head * .6, y1 - uy * head * .6
    shaft = tube(pts[:-1] + [(bx, by)], w)
    tip = poly([(x1 + ux * head * .4, y1 + uy * head * .4), (bx + nx * head * .62, by + ny * head * .62),
                (bx - nx * head * .62, by - ny * head * .62)])
    return shaft, tip


def bean(coll, name, col, head, body, limbs, skin=TAN):
    """A small round toy figure: head disc, bean body, tube limbs (each a list of points)."""
    for k, pts in enumerate(limbs):
        piece(f'{name}-limb{k}', tube(pts, .085, .075), col if k < 2 else DARK, coll, layer=.03, puff=.45)
    b = piece(f'{name}-body', Path().ellipse(*body), col, coll, layer=.01, puff=.5)
    P = Paint(256, 1.0, bg=skin)
    face(P, .5, .38, .9)
    h = piece(f'{name}-head', disc(*head), skin, coll, puff=.55, decal=P.image(f'{name}-hd'))
    two_eyes(h, head[0], head[1] - .02, .055, .03, coll, name)
    return b


# ---------------- moves ----------------
def i_yoyo(coll):
    piece('yo-string', tube([(.5, .06), (.5, .4)], .022), GREY, coll, layer=.05, puff=.3)
    ring_piece('yo-loop', .5, .08, .05, .022, GREY, coll, layer=.05, puff=.3)
    P = Paint(512, 1.0, bg=RED)
    P.stroke(Path().ellipse(.5, .5, .2, .2), .04, '#c2304a', closed=True)
    gloss(P, .36, .32, .1, .06)
    b = piece('yo', disc(.5, .62, .32), RED, coll, puff=.55, decal=P.image('yo-d'))
    piece('yo-hub', disc(.5, .62, .09), SUN, coll, layer=on(b, .5, .62), puff=.35)


def i_racecar(coll):
    for x in (.26, .74):
        piece(f'rc-tyre{x}', disc(x, .7, .13), DARK, coll, layer=-.06, puff=.5)
        piece(f'rc-hub{x}', disc(x, .7, .05), GREY, coll, layer=-.1, puff=.35)
    P = Paint(512, 1.0, bg=RED)
    P.fill(rrect(.08, .5, .92, .56, .02), WHITE, 1)
    gloss(P, .3, .4, .14, .04)
    piece('rc-body', Path().M(.04, .66).L(.06, .5).Q(.1, .44, .2, .44).L(.36, .44).Q(.44, .26, .58, .28)
          .L(.7, .3).Q(.8, .34, .86, .46).L(.96, .5).L(.96, .66).Z(), RED, coll, puff=.4, decal=P.image('rc-d'))
    piece('rc-glass', Path().M(.45, .42).Q(.52, .32, .6, .33).L(.68, .35).Q(.74, .38, .76, .43).Z(), SKY, coll,
          layer=-.03, puff=.25, rough=.15, coat=.9)
    piece('rc-wing', rrect(.02, .3, .14, .36, .02), PURPLE, coll, layer=.03, puff=.3)
    piece('rc-wingpost', tube([(.08, .34), (.1, .48)], .04), PURPLE, coll, layer=.04, puff=.3)


def i_sparkler(coll):
    piece('sk-stick', tube([(.2, .92), (.5, .5)], .045), GREY, coll, layer=.05, puff=.35)
    for k in range(8):
        a = math.radians(k * 45 + 22)
        c = (SUN, ORANGE, PINK, WHITE)[k % 4]
        piece(f'sk-ray{k}', tube([(.56 + .1 * math.cos(a), .44 + .1 * math.sin(a)),
                                  (.56 + .36 * math.cos(a), .44 + .36 * math.sin(a))], .05, .02), c, coll, layer=.02, puff=.35)
    piece('sk-core', poly(star_pts(.56, .44, .16, .07, 6)), SUN, coll, puff=.5)


def heart(cx, cy, s):
    return (Path().M(cx, cy + .32 * s).C(cx - .55 * s, cy - .02 * s, cx - .32 * s, cy - .42 * s, cx, cy - .18 * s)
            .C(cx + .32 * s, cy - .42 * s, cx + .55 * s, cy - .02 * s, cx, cy + .32 * s).Z())


def i_heart(coll):
    P = Paint(512, 1.0, bg=PINK)
    gloss(P, .36, .34, .08, .06)
    piece('ht', heart(.46, .54, .9), '#ff4f9a', coll, puff=.6, decal=P.image('ht-d'))
    piece('ht-small', heart(.8, .22, .32), PINK, coll, layer=-.02, puff=.45)
    for k, r in enumerate((.42, .5)):
        piece(f'ht-beat{k}', tube(ring(.46, .52, r, 10, 200, 240), .03), PINK, coll, layer=.04, puff=.3)


def i_coaster(coll):
    track = curve((.04, .86), (.3, .02), (.5, .9), (.74, .34), (.96, .5))
    piece('co-track', tube(track, .06), PURPLE, coll, layer=.03, puff=.4)
    for x in (.18, .5, .82):
        piece(f'co-leg{x}', tube([(x, .6), (x, .96)], .04), LILAC, coll, layer=.06, puff=.3)
    b = piece('co-car', Path().M(.62, .42).L(.86, .3).Q(.9, .36, .88, .44).L(.68, .56).Z(), RED, coll, puff=.45)
    piece('co-seat', disc(.78, .3, .05), SUN, coll, layer=.01, puff=.4)


def i_wave(coll):
    P = Paint(512, 1.0, bg=SKY)
    for y in (.72, .82):
        P.stroke(Path().M(.12, y).Q(.3, y - .05, .5, y).Q(.7, y + .05, .88, y), .025, '#bfeaff', closed=False)
    gloss(P, .3, .5, .1, .04)
    piece('wv', Path().M(.06, .9).L(.06, .62).C(.1, .3, .4, .08, .66, .16).C(.86, .22, .9, .42, .78, .5)
          .C(.7, .38, .58, .4, .6, .52).Q(.7, .62, .94, .62).L(.94, .9).Z(), SKY, coll, puff=.45, decal=P.image('wv-d'))
    piece('wv-foam', Path().M(.42, .2).C(.56, .08, .82, .14, .86, .34).C(.78, .3, .66, .32, .6, .4).C(.6, .3, .52, .24, .42, .2).Z(),
          WHITE, coll, layer=-.03, puff=.35)


def i_discoball(coll):
    piece('db-cord', tube([(.5, .02), (.5, .2)], .03), GREY, coll, layer=.05, puff=.3)
    P = Paint(512, 1.0, bg='#cfd2e8')
    for k in range(-4, 5):
        P.stroke(Path().M(.1, .5 + k * .09).L(.9, .5 + k * .09), .012, '#9a9cbc', closed=False)
        P.stroke(Path().M(.5 + k * .09, .1).Q(.5 + k * .13, .5, .5 + k * .09, .9), .012, '#9a9cbc', closed=False)
    for x, y, c in ((.38, .36, SKY), (.6, .3, PINK), (.66, .58, SUN), (.32, .62, PURPLE), (.5, .48, WHITE)):
        P.fill(rrect(x - .04, y - .04, x + .04, y + .04, .01), c, .9)
    gloss(P, .34, .3, .1, .07, .6)
    piece('db', disc(.5, .56, .36), '#cfd2e8', coll, puff=.65, decal=P.image('db-d'), rough=.2, coat=.8)
    piece('db-cap', rrect(.44, .17, .56, .24, .02), GREY, coll, layer=.02, puff=.3)
    for x, y, s in ((.12, .2, .08), (.88, .82, .07)):
        piece(f'db-sp{x}', poly(star_pts(x, y, s, s * .35, 4)), SUN, coll, layer=-.02, puff=.35)


def i_ferris(coll):
    for d in (-1, 1):
        piece(f'fw-leg{d}', tube([(.5, .5), (.5 + d * .22, .95)], .05), PURPLE, coll, layer=.06, puff=.35)
    ring_piece('fw-rim', .5, .44, .34, .04, PINK, coll, layer=.03, puff=.35)
    for k in range(4):
        a = math.radians(k * 45)
        piece(f'fw-spoke{k}', tube([(.5 - .33 * math.cos(a), .44 - .33 * math.sin(a)),
                                    (.5 + .33 * math.cos(a), .44 + .33 * math.sin(a))], .025), LILAC, coll, layer=.05, puff=.25)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        c = (SUN, SKY, LEAF, ORANGE)[k % 4]
        piece(f'fw-cab{k}', disc(.5 + .34 * math.cos(a), .44 + .34 * math.sin(a) + .03, .065), c, coll, puff=.45)
    piece('fw-hub', disc(.5, .44, .07), SUN, coll, layer=-.01, puff=.45)


def i_elephant(coll):
    G = '#a9b0d6'
    for x in (.36, .66):
        piece(f'el-leg{x}', rrect(x - .07, .62, x + .07, .88, .05), G, coll, layer=.03, puff=.4)
    piece('el-tail', tube(curve((.86, .5), (.94, .56), (.92, .66)), .03), G, coll, layer=.04, puff=.3)
    b = piece('el-body', Path().ellipse(.6, .56, .3, .22), G, coll, layer=.02, puff=.5)
    piece('el-trunk', tube(curve((.24, .5), (.1, .62), (.12, .8), (.06, .84)), .1, .06), G, coll, layer=.005, puff=.45)
    h = piece('el-head', disc(.3, .4, .2), G, coll, puff=.55)
    piece('el-ear', Path().ellipse(.46, .38, .13, .17), '#c3c8e6', coll, layer=on(h, .44, .38), puff=.35)
    piece('el-earin', Path().ellipse(.46, .39, .08, .11), PINK, coll, layer=on(h, .44, .38) - .02, puff=.25)
    dot_eye('el-eye', h, .26, .34, .03, coll)


def i_pudding(coll):
    piece('pd-plate', Path().ellipse(.5, .84, .42, .1), LILAC, coll, layer=.03, puff=.35)
    P = Paint(512, 1.0, bg='#ffd76a')
    gloss(P, .32, .5, .05, .16, .4)
    b = piece('pd', Path().M(.18, .82).L(.28, .36).Q(.5, .3, .72, .36).L(.82, .82).Q(.5, .9, .18, .82).Z(), '#ffd76a', coll,
              layer=.01, puff=.45, decal=P.image('pd-d'))
    piece('pd-top', Path().M(.27, .4).Q(.28, .26, .5, .26).Q(.72, .26, .73, .4).Q(.66, .5, .6, .42).Q(.52, .54, .44, .44)
          .Q(.36, .52, .27, .4).Z(), BROWN, coll, layer=-.01, puff=.35, rough=.2, coat=.8)
    piece('pd-cherry', disc(.5, .2, .07), RED, coll, layer=-.03, puff=.5, rough=.2, coat=.8)


def i_shaky(coll):
    P = Paint(512, 1.0, bg=SUN)
    face(P, .5, .5, 1, 'wobble')
    gloss(P, .36, .24, .12, .06)
    f = piece('sh', disc(.5, .5, .36), SUN, coll, puff=.6, decal=P.image('sh-d'))
    two_eyes(f, .5, .42, .12, .055, coll, 'sh')
    for d in (-1, 1):
        for k, r in enumerate((.43, .5)):
            piece(f'sh-line{d}{k}', tube(ring(.5, .5, r, 10, 90 - d * 90 - 25, 90 - d * 90 + 25), .03), ORANGE, coll,
                  layer=.04, puff=.3)


def i_dancer(coll):
    bean(coll, 'dn', PURPLE, (.44, .22, .13), (.48, .52, .14, .2),
         [[(.4, .42), (.24, .28), (.18, .1)], [(.56, .44), (.74, .56), (.86, .5)], [(.44, .66), (.36, .94)],
          [(.54, .66), (.7, .8), (.66, .94)]])
    piece('dn-star', poly(star_pts(.82, .16, .1, .04)), SUN, coll, layer=-.02, puff=.4)


def i_ghost(coll):
    P = Paint(512, 1.0, bg=WHITE)
    face(P, .5, .46, 1, 'o')
    gloss(P, .36, .24, .1, .06)
    p = Path().M(.16, .86).L(.16, .44).C(.16, .1, .84, .1, .84, .44).L(.84, .86)
    for k in range(4):
        x = .84 - k * .17
        p.Q(x - .045, .76, x - .085, .86).Q(x - .125, .96, x - .17, .86)
    g = piece('gh', p.Z(), WHITE, coll, puff=.55, decal=P.image('gh-d'))
    two_eyes(g, .5, .4, .11, .05, coll, 'gh')


def i_tumbler(coll):
    bean(coll, 'tb', ORANGE, (.5, .74, .12), (.5, .46, .12, .18),
         [[(.42, .58), (.3, .74), (.22, .9)], [(.58, .58), (.7, .74), (.78, .9)], [(.44, .32), (.26, .14)],
          [(.56, .32), (.76, .12)]])
    for k, r in enumerate((.42,)):
        piece(f'tb-swoosh{k}', tube(ring(.5, .5, r, 16, 200, 290), .035), SKY, coll, layer=.05, puff=.3)


def i_firecracker(coll):
    piece('fc-fuse', tube(curve((.5, .3), (.56, .16), (.68, .12)), .03), BROWN, coll, layer=.03, puff=.3)
    P = Paint(512, 1.0, bg=RED)
    for y in (.44, .76):
        P.fill(rrect(.26, y - .03, .74, y + .03, .01), SUN, 1)
    gloss(P, .36, .5, .05, .16, .4)
    piece('fc', rrect(.28, .28, .72, .92, .1), RED, coll, layer=.01, puff=.45, decal=P.image('fc-d'))
    piece('fc-spark', poly(star_pts(.74, .12, .12, .045, 6)), SUN, coll, layer=-.02, puff=.4)


def i_boom(coll):
    piece('bm-out', poly(star_pts(.5, .5, .46, .26, 10, -72)), ORANGE, coll, layer=.02, puff=.4)
    P = Paint(256, 1.0, bg=SUN)
    gloss(P, .42, .38, .06, .04)
    piece('bm-in', poly(star_pts(.5, .5, .28, .15, 8, -60)), SUN, coll, puff=.45, decal=P.image('bm-d'))


def leaf_path(cx, cy, s, a):
    ca, sa = math.cos(a), math.sin(a)
    pts = [(-.5, 0), (-.2, -.32), (.2, -.3), (.5, 0), (.2, .3), (-.2, .32)]
    R = lambda x, y: (cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca))
    p = Path().M(*R(-.5, 0)).C(*R(-.25, -.42), *R(.25, -.38), *R(.5, 0)).C(*R(.25, .38), *R(-.25, .42), *R(-.5, 0))
    return p.Z()


def i_leaves(coll):
    for k, (cx, cy, s, a, c) in enumerate(((.38, .4, .52, -.7, ORANGE), (.62, .64, .5, .5, '#e0453c'))):
        P = Paint(256, 1.0, bg=c)
        P.stroke(Path().M(.12, .5).L(.88, .5), .04, '#ffd4a0', closed=False)
        piece(f'lf{k}', leaf_path(cx, cy, s, a), c, coll, layer=k * -.02, puff=.35)
        piece(f'lf-vein{k}', tube([(cx - .2 * math.cos(a) * s * 2, cy - .2 * math.sin(a) * s * 2),
                                   (cx + .2 * math.cos(a) * s * 2, cy + .2 * math.sin(a) * s * 2)], .022), '#ffd4a0',
              coll, layer=k * -.02 - .02, puff=.2)
    piece('lf-stem', tube([(.14, .66), (.24, .54)], .03), BROWN, coll, layer=.02, puff=.3)


def i_ufo(coll):
    piece('uf-dome', Path().M(.3, .46).C(.3, .2, .7, .2, .7, .46).Z(), '#bfeaff', coll, layer=.02, puff=.5, rough=.15, coat=.9)
    P = Paint(512, 1.0, bg=PURPLE)
    gloss(P, .3, .42, .14, .04)
    s = piece('uf-saucer', Path().ellipse(.5, .52, .44, .14), PURPLE, coll, puff=.4, decal=P.image('uf-d'))
    for x in (.24, .4, .6, .76):
        piece(f'uf-light{x}', disc(x, .56, .04), SUN, coll, layer=on(s, x, .56), puff=.35)
    piece('uf-beam', Path().M(.42, .64).L(.58, .64).L(.7, .94).L(.3, .94).Z(), '#fff2a8', coll, layer=.04, puff=.15)
    dot_eye('uf-alien', s, .5, .34, .05, coll)


def i_shades(coll):
    piece('sd-bridge', tube(curve((.42, .44), (.5, .38), (.58, .44)), .035), DARK, coll, layer=.02, puff=.3)
    for d in (-1, 1):
        P = Paint(256, 1.0, bg=DARK)
        P.stroke(Path().M(.25, .3).L(.45, .2), .06, '#ffffff', .55, closed=False)
        P.stroke(Path().M(.3, .45).L(.4, .4), .05, '#ffffff', .4, closed=False)
        piece(f'sd-lens{d}', Path().M(.5 + d * .06, .38).L(.5 + d * .42, .36).Q(.5 + d * .42, .7, .5 + d * .24, .68)
              .Q(.5 + d * .08, .66, .5 + d * .06, .38).Z(), DARK, coll, puff=.4, decal=P.image(f'sd-d{d}'), rough=.15, coat=.9)
        piece(f'sd-arm{d}', tube([(.5 + d * .4, .38), (.5 + d * .47, .3)], .035), DARK, coll, layer=.03, puff=.3)


def i_hero(coll):
    P = Paint(512, 1.0, bg=SKY)
    gloss(P, .34, .26, .1, .05)
    s = piece('hr', Path().M(.5, .06).L(.86, .18).Q(.86, .7, .5, .94).Q(.14, .7, .14, .18).Z(), SKY, coll, puff=.45,
              decal=P.image('hr-d'))
    piece('hr-bolt', poly([(.56, .2), (.34, .54), (.48, .54), (.42, .8), (.66, .44), (.52, .44), (.6, .2)]), SUN, coll,
          layer=on(s, .5, .5), puff=.35)


def i_tv(coll):
    for d in (-1, 1):
        piece(f'tv-ant{d}', tube([(.5, .26), (.5 + d * .18, .06)], .03), GREY, coll, layer=.05, puff=.3)
        piece(f'tv-foot{d}', rrect(.5 + d * .26 - .06, .84, .5 + d * .26 + .06, .94, .03), DARK, coll, layer=.04, puff=.3)
    b = piece('tv', rrect(.08, .24, .92, .88, .12), PURPLE, coll, layer=.01, puff=.4)
    P = Paint(256, 1.0, bg=SKY)
    for k, c in enumerate((PINK, SUN, LEAF, WHITE, ORANGE)):
        P.fill(rrect(.08 + k * .17, .1, .2 + k * .17, .9, .0), c, .55)
    gloss(P, .3, .26, .12, .06, .6)
    piece('tv-screen', rrect(.16, .32, .7, .8, .08), SKY, coll, layer=on(b, .43, .56), puff=.25, decal=P.image('tv-d'),
          rough=.15, coat=.9)
    for y in (.44, .62):
        piece(f'tv-knob{y}', disc(.81, y, .045), SUN, coll, layer=on(b, .81, y), puff=.35)


def i_carousel(coll):
    piece('cr-pole', tube([(.5, .3), (.5, .84)], .05), GOLD, coll, layer=.04, puff=.35)
    for x in (.22, .78):
        piece(f'cr-post{x}', tube([(x, .38), (x, .82)], .03), GOLD, coll, layer=.05, puff=.3)
    P = Paint(512, 1.0, bg=RED)
    for k in range(5):
        if k % 2:
            P.fill(poly([(.5, .02), (.1 + k * .16, .4), (.26 + k * .16, .4)]), WHITE, 1)
    piece('cr-roof', Path().M(.5, .06).L(.92, .36).Q(.5, .44, .08, .36).Z(), RED, coll, puff=.4, decal=P.image('cr-d'))
    piece('cr-flag', poly([(.5, .02), (.5, .1), (.6, .06)]), SUN, coll, layer=.03, puff=.25)
    piece('cr-base', Path().ellipse(.5, .84, .4, .08), PURPLE, coll, layer=.02, puff=.35)
    b = piece('cr-horse', Path().M(.32, .58).Q(.38, .5, .5, .52).L(.58, .46).Q(.66, .42, .68, .5).L(.66, .58)
              .Q(.62, .66, .5, .66).Q(.38, .68, .32, .58).Z(), WHITE, coll, layer=.0, puff=.4)
    piece('cr-mane', Path().ellipse(.6, .45, .05, .03), PINK, coll, layer=on(b, .6, .48), puff=.3)


def i_domino(coll):
    P = Paint(512, 1.0, bg=WHITE)
    P.fill(rrect(.26, .48, .74, .52, .01), GREY, 1)
    for x, y in ((.5, .3), (.38, .64), (.5, .74), (.62, .84)):
        P.fill(disc(x, y, .055), DARK, 1)
    gloss(P, .36, .16, .08, .03)
    piece('dm', rrect(.22, .06, .78, .94, .1), WHITE, coll, puff=.4, decal=P.image('dm-d'))


def i_parachute(coll):
    for x in (.14, .38, .62, .86):
        piece(f'pc-line{x}', tube([(x, .4), (.5, .72)], .018), GREY, coll, layer=.04, puff=.25)
    P = Paint(512, 1.0, bg=SUN)
    for k in range(4):
        if k % 2 == 0:
            P.fill(rrect(.08 + k * .21, 0, .29 + k * .21, 1, 0), PINK, 1)
    gloss(P, .3, .2, .1, .04)
    piece('pc', Path().M(.06, .42).C(.06, .04, .94, .04, .94, .42).Q(.82, .36, .72, .42).Q(.6, .36, .5, .42)
          .Q(.4, .36, .28, .42).Q(.18, .36, .06, .42).Z(), SUN, coll, puff=.4, decal=P.image('pc-d'))
    piece('pc-box', rrect(.4, .7, .6, .9, .04), BROWN, coll, layer=.01, puff=.4)


def i_comet(coll):
    piece('cm-tail', Path().M(.62, .3).Q(.3, .3, .04, .96).Q(.4, .64, .7, .58).Z(), ORANGE, coll, layer=.03, puff=.35)
    piece('cm-tail2', Path().M(.62, .36).Q(.42, .42, .22, .82).Q(.46, .6, .66, .52).Z(), PINK, coll, layer=.02, puff=.3)
    P = Paint(256, 1.0, bg=SUN)
    gloss(P, .4, .36, .07, .05)
    piece('cm', poly(star_pts(.68, .4, .28, .13)), SUN, coll, puff=.5, decal=P.image('cm-d'))


def mask(coll, name, cx, cy, s, col, mouth, layer):
    P = Paint(256, 1.0, bg=col)
    P.fill(disc(.33, .4, .09, .07), DARK, 1)
    P.fill(disc(.67, .4, .09, .07), DARK, 1)
    if mouth == 'smile':
        P.stroke(Path().M(.3, .62).Q(.5, .84, .7, .62), .06, DARK, closed=False)
    else:
        P.stroke(Path().M(.3, .76).Q(.5, .56, .7, .76), .06, DARK, closed=False)
    gloss(P, .3, .2, .08, .04)
    piece(name, Path().M(cx - .5 * s, cy - .42 * s).Q(cx, cy - .54 * s, cx + .5 * s, cy - .42 * s)
          .Q(cx + .5 * s, cy + .28 * s, cx, cy + .5 * s).Q(cx - .5 * s, cy + .28 * s, cx - .5 * s, cy - .42 * s).Z(),
          col, coll, layer=layer, puff=.4, decal=P.image(name + '-d'))


def i_masks(coll):
    mask(coll, 'mk-sad', .64, .58, .6, SKY, 'frown', .03)
    mask(coll, 'mk-happy', .38, .42, .6, SUN, 'smile', 0)


def foot(coll, name, cx, cy, s, a, col):
    ca, sa = math.cos(a), math.sin(a)
    R = lambda x, y: (cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca))
    piece(name, Path().ellipse(*R(0, .12), .2 * s, .3 * s, a), col, coll, layer=.01, puff=.45)
    for k, (x, y, r) in enumerate(((-.14, -.3, .08), (-.02, -.36, .065), (.09, -.34, .055), (.17, -.27, .045))):
        piece(f'{name}-toe{k}', disc(*R(x, y), r * s), col, coll, puff=.45)


def i_feet(coll):
    foot(coll, 'ft-l', .32, .6, .78, -.2, PINK)
    foot(coll, 'ft-r', .68, .4, .78, .2, '#ffb48a')


def i_slot(coll):
    piece('sl-lever', tube([(.88, .62), (.94, .3)], .04), GREY, coll, layer=.04, puff=.3)
    piece('sl-knob', disc(.94, .26, .07), RED, coll, layer=.03, puff=.45)
    b = piece('sl', rrect(.1, .16, .86, .92, .12), RED, coll, layer=.01, puff=.4)
    P = Paint(512, 1.0, bg=WHITE)
    for k, c in enumerate((SUN, PINK, SUN)):
        P.fill(poly(star_pts(.2 + k * .3, .5, .12, .05)), c, 1)
        if k:
            P.fill(rrect(k * .3 + .03 - .02, .1, k * .3 + .05, .9, .01), LILAC, 1)
    piece('sl-win', rrect(.18, .36, .78, .66, .06), WHITE, coll, layer=on(b, .48, .5), puff=.25, decal=P.image('sl-d'))
    piece('sl-top', rrect(.24, .06, .72, .2, .06), SUN, coll, layer=.02, puff=.35)


def i_firework(coll):
    for k in range(12):
        a = math.radians(k * 30)
        c = (PINK, SUN, SKY, LEAF)[k % 4]
        piece(f'fk-ray{k}', tube([(.5 + .12 * math.cos(a), .5 + .12 * math.sin(a)),
                                  (.5 + .34 * math.cos(a), .5 + .34 * math.sin(a))], .045, .025), c, coll, layer=.02, puff=.35)
        piece(f'fk-dot{k}', disc(.5 + .42 * math.cos(a), .5 + .42 * math.sin(a), .04), c, coll, layer=.01, puff=.4)
    piece('fk-core', disc(.5, .5, .1), WHITE, coll, puff=.5)


# ---------------- looks (style marks) ----------------
def i_rainbow(coll):
    for k, c in enumerate((RED, ORANGE, SUN, LEAF, SKY, PURPLE)):
        piece(f'rb{k}', tube(ring(.5, .72, .4 - k * .05, 32, 180, 360), .055), c, coll, layer=k * .005, puff=.35)
    for x in (.14, .86):
        piece(f'rb-cloud{x}', Path().ellipse(x, .76, .14, .09), WHITE, coll, layer=-.02, puff=.45)


def i_candy(coll):
    for d in (-1, 1):
        piece(f'cd-end{d}', poly([(.5 + d * .24, .5), (.5 + d * .46, .3), (.5 + d * .42, .5), (.5 + d * .46, .7)]), PINK,
              coll, layer=.03, puff=.35)
    P = Paint(512, 1.0, bg=PINK)
    for k in range(-3, 4):
        P.stroke(Path().M(.3 + k * .16, .1).L(.7 + k * .16, .9), .06, WHITE, closed=False)
    gloss(P, .36, .3, .1, .05)
    piece('cd', disc(.5, .5, .26), PINK, coll, puff=.6, decal=P.image('cd-d'))


def i_bubbles(coll):
    for k, (x, y, r) in enumerate(((.42, .56, .3), (.78, .26, .14), (.8, .72, .1))):
        P = Paint(256, 1.0, bg='#cdeefe')
        P.stroke(Path().ellipse(.5, .5, .43, .43), .05, '#ffffff', .6)
        gloss(P, .34, .3, .12, .07, .85)
        piece(f'bb{k}', disc(x, y, r), '#cdeefe', coll, layer=k * -.01, puff=.6, decal=P.image(f'bb-d{k}'), rough=.1, coat=1)


def i_pencil(coll):
    a = math.radians(-45)
    P = Paint(512, 1.0, bg=SUN)
    P.fill(rrect(0, .62, 1, .7, 0), '#e8b000', 1)
    piece('pn', Path().M(.3, .9).L(.1, .7).L(.66, .14).L(.86, .34).Z(), SUN, coll, layer=.01, puff=.4, decal=P.image('pn-d'))
    piece('pn-band', Path().M(.66, .14).L(.86, .34).L(.9, .3).L(.7, .1).Z(), GREY, coll, layer=0, puff=.4)
    piece('pn-rubber', Path().M(.7, .1).L(.9, .3).Q(.98, .2, .9, .1).Q(.8, .02, .7, .1).Z(), PINK, coll, puff=.4)
    piece('pn-wood', poly([(.1, .7), (.3, .9), (.06, .96)]), TAN, coll, layer=.0, puff=.35)
    piece('pn-lead', poly([(.06, .84), (.16, .94), (.04, .98)]), DARK, coll, layer=-.01, puff=.3)


def skyline(coll, name, sky, sky2, lit):
    P = Paint(512, 1.0, bg=sky)
    P.fill(rrect(0, .45, 1, 1, 0), sky2, .7)
    P.fill(disc(.76, .24, .08), lit, 1)
    for x0, x1, y in ((.1, .3, .48), (.3, .46, .3), (.46, .64, .56), (.64, .9, .4)):
        P.fill(rrect(x0, y, x1 - .02, 1, 0), DARK, 1)
        for wy in [y + .07 + k * .1 for k in range(int((.85 - y) / .1))]:
            for wx in (x0 + .04, x0 + (x1 - x0) / 2):
                P.fill(rrect(wx, wy, wx + .04, wy + .04, .005), lit, .95)
    gloss(P, .3, .16, .14, .04, .3)
    piece(name, rrect(.08, .08, .92, .92, .16), sky, coll, puff=.3, decal=P.image(name + '-d'))


def i_nightcity(coll):
    skyline(coll, 'nc', '#3b3f9a', '#6a4fc2', SUN)


def i_citydusk(coll):
    skyline(coll, 'cdk', '#ff9a6e', '#ff6fa0', '#fff2a8')


def i_coin(coll):
    P = Paint(512, 1.0, bg=GOLD)
    P.stroke(Path().ellipse(.5, .5, .32, .32), .035, '#e0a020')
    P.fill(poly(star_pts(.5, .52, .18, .08)), '#ffe08a', 1)
    gloss(P, .36, .28, .1, .05)
    piece('cn', disc(.5, .5, .4), GOLD, coll, puff=.4, decal=P.image('cn-d'), rough=.25, coat=.6)


def i_bridge(coll):
    piece('br-water', rrect(.04, .78, .96, .92, .06), SKY, coll, layer=.05, puff=.3)
    for x in (.24, .76):
        piece(f'br-tower{x}', rrect(x - .05, .14, x + .05, .82, .03), RED, coll, layer=.02, puff=.4)
    piece('br-cable', tube(curve((.04, .3), (.24, .16), (.5, .52), (.76, .16), (.96, .3)), .025), '#e0453c', coll, layer=.03, puff=.3)
    piece('br-deck', rrect(.02, .56, .98, .64, .02), '#e0453c', coll, puff=.35)


def i_wavy(coll):
    pts = [(.06 + .88 * k / 40, .5 + .16 * math.sin(k / 40 * math.tau * 1.5)) for k in range(41)]
    piece('wy', tube(pts, .12), PURPLE, coll, puff=.5)


def i_unicorn(coll):
    piece('un-horn', poly([(.52, .2), (.62, .22), (.66, .02)]), GOLD, coll, layer=.02, puff=.4)
    for k, (c, pts) in enumerate(((PINK, [(.66, .2), (.86, .34), (.9, .6)]), (PURPLE, [(.7, .3), (.84, .5), (.82, .78)]),
                                  (SKY, [(.62, .42), (.74, .62), (.7, .9)]))):
        piece(f'un-mane{k}', tube(curve(*pts), .1, .05), c, coll, layer=.03 + k * .002, puff=.4)
    P = Paint(512, 1.0, bg=WHITE)
    P.fill(disc(.2, .74, .05, .035), '#ff8fb8', .8)
    P.fill(disc(.38, .64, .06, .04), CHEEK, .5)
    gloss(P, .5, .3, .08, .05)
    h = piece('un', Path().M(.5, .2).Q(.7, .2, .72, .46).L(.72, .9).L(.42, .9).Q(.42, .78, .3, .78).Q(.08, .8, .1, .66)
              .Q(.14, .5, .3, .4).Q(.38, .22, .5, .2).Z(), WHITE, coll, puff=.5, decal=P.image('un-d'))
    piece('un-ear', poly([(.48, .24), (.56, .06), (.6, .26)]), WHITE, coll, layer=.01, puff=.35)
    dot_eye('un-eye', h, .44, .44, .04, coll)


def i_lollipop(coll):
    piece('lp-stick', tube([(.5, .62), (.5, .96)], .05), WHITE, coll, layer=.03, puff=.35)
    P = Paint(512, 1.0, bg=SUN)
    pts = [(.5 + .028 * t * math.cos(t), .5 + .028 * t * math.sin(t)) for t in [i / 8 for i in range(0, 110)]]
    p = Path().M(*pts[0])
    for q in pts[1:]:
        p.L(*q)
    P.stroke(p, .08, PINK, closed=False)
    gloss(P, .34, .26, .1, .05)
    piece('lp', disc(.5, .4, .34), SUN, coll, puff=.45, decal=P.image('lp-d'))


def i_flame(coll):
    piece('fl', Path().M(.5, .94).C(.14, .92, .12, .56, .3, .4).C(.34, .54, .4, .54, .42, .5).C(.36, .3, .5, .12, .58, .04)
          .C(.62, .26, .9, .4, .84, .7).C(.8, .88, .66, .94, .5, .94).Z(), ORANGE, coll, layer=.01, puff=.5)
    P = Paint(256, 1.0, bg=SUN)
    gloss(P, .44, .5, .06, .1, .4)
    piece('fl-in', Path().M(.5, .9).C(.3, .88, .32, .66, .42, .56).C(.44, .66, .5, .66, .52, .6).C(.5, .5, .56, .42, .6, .38)
          .C(.66, .52, .74, .64, .7, .76).C(.66, .86, .6, .9, .5, .9).Z(), SUN, coll, puff=.45, decal=P.image('fl-d'))


def i_icecube(coll):
    P = Paint(512, 1.0, bg='#bfeaff')
    P.stroke(Path().M(.24, .3).L(.24, .7), .05, '#ffffff', .6, closed=False)
    gloss(P, .36, .26, .12, .06, .8)
    piece('ic', rrect(.14, .16, .86, .86, .18), '#bfeaff', coll, puff=.4, decal=P.image('ic-d'), rough=.08, coat=1)
    piece('ic-sp', poly(star_pts(.8, .18, .12, .04, 4)), WHITE, coll, layer=-.03, puff=.35)


def i_galaxy(coll):
    P = Paint(512, 1.0, bg='#3b2a8a')
    for k in range(2):
        pts = [(.5 + .02 * t * math.cos(t + k * math.pi), .5 + .012 * t * math.sin(t + k * math.pi)) for t in
               [i / 6 for i in range(0, 110)]]
        p = Path().M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
        P.stroke(p, .05, PINK if k else SKY, .9, closed=False)
    P.fill(disc(.5, .5, .08), '#fff2c8', 1)
    for x, y in ((.24, .24), (.76, .3), (.3, .78), (.8, .74), (.6, .16)):
        P.fill(poly(star_pts(x, y, .035, .012, 4)), WHITE, 1)
    gloss(P, .34, .24, .12, .05, .35)
    piece('gx', disc(.5, .5, .42), '#3b2a8a', coll, puff=.45, decal=P.image('gx-d'))


def i_donut(coll):
    ring_piece('dn-dough', .5, .52, .26, .3, TAN, coll, layer=.02, puff=.28)
    P = Paint(512, 1.0, bg=PINK)
    for k in range(18):
        a = k * 2.4
        x, y = .5 + .38 * math.cos(a), .5 + .38 * math.sin(a)
        P.stroke(Path().M(x, y).L(x + .05 * math.cos(a * 3), y + .05 * math.sin(a * 3)), .025,
                 (SUN, SKY, WHITE, LEAF)[k % 4], closed=False)
    ring_piece('dn-icing', .5, .5, .25, .24, PINK, coll, layer=-.03, puff=.5, decal=P.image('dn-d'))


def i_tiger(coll):
    OR = '#ff9a3c'
    for d in (-1, 1):
        piece(f'tg-ear{d}', disc(.5 + d * .28, .22, .11), OR, coll, layer=.02, puff=.4)
        piece(f'tg-earin{d}', disc(.5 + d * .28, .23, .05), PINK, coll, layer=.01, puff=.3)
    P = Paint(512, 1.0, bg=OR)
    for d in (-1, 1):
        for k, y in enumerate((.36, .5, .64)):
            P.fill(poly([(.5 + d * .5, y - .04), (.5 + d * (.36 - k * .02), y), (.5 + d * .5, y + .04)]), DARK, 1)
    for k, x in enumerate((.42, .5, .58)):
        P.fill(poly([(x - .03, .1), (x + .03, .1), (x, .22 + (k == 1) * .04)]), DARK, 1)
    gloss(P, .34, .26, .1, .05)
    h = piece('tg', disc(.5, .54, .38), OR, coll, puff=.5, decal=P.image('tg-d'))
    P2 = Paint(256, 1.0, bg=WHITE)
    P2.fill(Path().ellipse(.5, .3, .16, .1), '#ff7aa8', 1)
    P2.stroke(Path().M(.5, .38).L(.5, .52), .04, DARK, closed=False)
    P2.stroke(Path().M(.3, .52).Q(.4, .62, .5, .52).Q(.6, .62, .7, .52), .04, DARK, closed=False)
    piece('tg-muzzle', Path().ellipse(.5, .7, .18, .13), WHITE, coll, layer=on(h, .5, .7), puff=.35, decal=P2.image('tg-m'))
    two_eyes(h, .5, .48, .13, .045, coll, 'tg')


def i_melon(coll):
    piece('ml-rind', Path().M(.06, .3).Q(.5, .3, .94, .3).Q(.94, .92, .5, .92).Q(.06, .92, .06, .3).Z(), '#2fae4a', coll,
          layer=.02, puff=.25)
    P = Paint(512, 1.0, bg='#ff5a6e')
    for x, y in ((.3, .4), (.5, .5), (.7, .4), (.4, .66), (.6, .66)):
        P.fill(Path().ellipse(x, y, .025, .04), DARK, 1)
    gloss(P, .3, .24, .12, .04)
    piece('ml', Path().M(.12, .3).Q(.5, .3, .88, .3).Q(.86, .82, .5, .82).Q(.14, .82, .12, .3).Z(), '#ff5a6e', coll,
          puff=.5, decal=P.image('ml-d'))


def i_melting(coll):
    P = Paint(512, 1.0, bg=SUN)
    face(P, .5, .4, 1, 'smile')
    gloss(P, .36, .18, .12, .05)
    f = piece('mt', Path().M(.14, .5).C(.14, .1, .86, .1, .86, .5).L(.86, .66).Q(.86, .78, .78, .78).Q(.72, .78, .72, .86)
              .Q(.72, .94, .64, .94).Q(.56, .94, .56, .84).Q(.56, .78, .5, .78).L(.3, .78).Q(.24, .78, .24, .88)
              .Q(.24, .94, .18, .94).Q(.14, .94, .14, .86).Z(), SUN, coll, puff=.5, decal=P.image('mt-d'))
    piece('mt-puddle', Path().ellipse(.5, .9, .44, .07), SUN, coll, layer=.03, puff=.25)
    two_eyes(f, .5, .34, .12, .05, coll, 'mt')


def i_volcano(coll):
    for k, (x, y, r) in enumerate(((.4, .14, .08), (.52, .08, .07), (.62, .16, .06))):
        piece(f'vc-smoke{k}', disc(x, y, r), GREY, coll, layer=.04, puff=.4)
    P = Paint(512, 1.0, bg=BROWN)
    P.fill(Path().M(.34, .28).L(.66, .28).L(.62, .5).Q(.58, .56, .56, .46).L(.5, .62).Q(.46, .66, .44, .54).L(.38, .44).Z(),
           ORANGE, 1)
    gloss(P, .3, .5, .04, .12, .3)
    piece('vc', Path().M(.04, .92).L(.34, .28).Q(.5, .22, .66, .28).L(.96, .92).Z(), BROWN, coll, puff=.4,
          decal=P.image('vc-d'))
    piece('vc-lava', Path().ellipse(.5, .28, .16, .05), ORANGE, coll, layer=-.01, puff=.3)


def i_gem(coll):
    P = Paint(512, 1.0, bg=SKY)
    for a, b in (((.08, .36), (.5, .92)), ((.92, .36), (.5, .92)), ((.3, .12), (.36, .36)), ((.7, .12), (.64, .36)),
                 ((.36, .36), (.5, .92)), ((.64, .36), (.5, .92))):
        P.stroke(Path().M(*a).L(*b), .02, '#ffffff', .6, closed=False)
    P.stroke(Path().M(.08, .36).L(.92, .36), .025, '#ffffff', .7, closed=False)
    gloss(P, .3, .24, .08, .05, .7)
    piece('gm', poly([(.28, .12), (.72, .12), (.92, .36), (.5, .92), (.08, .36)]), SKY, coll, puff=.35,
          decal=P.image('gm-d'), rough=.08, coat=1)


def i_choco(coll):
    P = Paint(512, 1.0, bg=BROWN)
    for x in (.33, .66):
        P.stroke(Path().M(x, 0).L(x, 1), .03, '#5c3a26', closed=False)
    for y in (.25, .5):
        P.stroke(Path().M(0, y).L(1, y), .03, '#5c3a26', closed=False)
    gloss(P, .2, .1, .1, .04)
    piece('ch', rrect(.18, .06, .82, .78, .06), BROWN, coll, layer=.02, puff=.3, decal=P.image('ch-d'))
    P2 = Paint(256, 1.0, bg=RED)
    P2.fill(rrect(0, .3, 1, .45, 0), SUN, 1)
    piece('ch-wrap', Path().M(.14, .5).L(.3, .56).L(.5, .5).L(.7, .56).L(.86, .5).L(.86, .94).L(.14, .94).Z(), RED, coll,
          puff=.35, decal=P2.image('ch-w'))


def i_longneck(coll):
    G = '#5fd06a'
    for x in (.42, .52, .7, .8):
        piece(f'ln-leg{x}', rrect(x - .05, .66, x + .05, .9, .04), '#45b054', coll, layer=.03, puff=.4)
    piece('ln-tail', tube(curve((.82, .6), (.94, .66), (.98, .58)), .1, .03), G, coll, layer=.02, puff=.4)
    b = piece('ln-body', Path().ellipse(.62, .6, .26, .16), G, coll, layer=.01, puff=.5)
    piece('ln-neck', tube(curve((.44, .56), (.3, .4), (.26, .2)), .12, .09), G, coll, layer=.005, puff=.45)
    P = Paint(256, 1.0, bg=G)
    P.fill(disc(.56, .64, .1, .06), CHEEK, .5)
    h = piece('ln-head', Path().ellipse(.22, .16, .12, .09), G, coll, puff=.5, decal=P.image('ln-d'))
    dot_eye('ln-eye', h, .2, .13, .03, coll)
    for x, y in ((.56, .5), (.68, .46), (.62, .58)):
        piece(f'ln-spot{x}', disc(x, y, .035), '#3a9a48', coll, layer=on(b, x, y), puff=.2)


# ---------------- scene marks (the keep panel's summary) ----------------
def i_sun(coll):
    for k in range(10):
        a = math.radians(k * 36)
        piece(f'sn-ray{k}', poly([(.5 + .3 * math.cos(a - .2), .5 + .3 * math.sin(a - .2)),
                                  (.5 + .47 * math.cos(a), .5 + .47 * math.sin(a)),
                                  (.5 + .3 * math.cos(a + .2), .5 + .3 * math.sin(a + .2))]), ORANGE, coll, layer=.02, puff=.35)
    P = Paint(512, 1.0, bg=SUN)
    face(P, .5, .5, .9, 'smile')
    gloss(P, .38, .32, .08, .05)
    s = piece('sn', disc(.5, .5, .32), SUN, coll, puff=.5, decal=P.image('sn-d'))
    two_eyes(s, .5, .44, .1, .04, coll, 'sn')


def i_fish(coll):
    piece('fs-tail', poly([(.74, .5), (.96, .3), (.92, .5), (.96, .7)]), ORANGE, coll, layer=.02, puff=.4)
    piece('fs-fin', Path().M(.4, .32).Q(.5, .14, .64, .3).Z(), ORANGE, coll, layer=.02, puff=.35)
    P = Paint(512, 1.0, bg=ORANGE)
    for x in (.38, .62):
        P.fill(rrect(x - .05, 0, x + .05, 1, .0), WHITE, 1)
    gloss(P, .32, .32, .1, .05)
    f = piece('fs', Path().ellipse(.46, .5, .36, .24), ORANGE, coll, puff=.5, decal=P.image('fs-d'))
    dot_eye('fs-eye', f, .24, .46, .045, coll)


def i_sunset(coll):
    P = Paint(512, 1.0, bg='#ff9a6e')
    P.fill(rrect(0, 0, 1, .35, 0), '#ff6fa0', .7)
    P.fill(disc(.5, .62, .2), SUN, 1)
    P.fill(rrect(0, .62, 1, 1, 0), '#5b8ee0', 1)
    for y, w in ((.7, .3), (.8, .2), (.9, .12)):
        P.stroke(Path().M(.5 - w, y).L(.5 + w, y), .03, '#ffd76a', .9, closed=False)
    gloss(P, .3, .16, .14, .04, .3)
    piece('ss', rrect(.08, .08, .92, .92, .16), '#ff9a6e', coll, puff=.3, decal=P.image('ss-d'))


def i_snowman(coll):
    piece('sm-low', disc(.5, .72, .24), WHITE, coll, layer=.02, puff=.55)
    P = Paint(256, 1.0, bg=WHITE)
    face(P, .5, .52, .9, 'smile')
    h = piece('sm-head', disc(.5, .38, .18), WHITE, coll, layer=.0, puff=.55, decal=P.image('sm-d'))
    two_eyes(h, .5, .34, .06, .028, coll, 'sm')
    piece('sm-nose', poly([(.5, .38), (.5, .44), (.66, .42)]), ORANGE, coll, layer=on(h, .52, .41), puff=.35)
    piece('sm-brim', rrect(.3, .2, .7, .25, .02), DARK, coll, layer=-.01, puff=.3)
    piece('sm-hat', rrect(.37, .04, .63, .22, .03), DARK, coll, layer=-.005, puff=.35)
    piece('sm-band', rrect(.37, .16, .63, .2, .0), RED, coll, layer=-.02, puff=.2)
    piece('sm-scarf', rrect(.32, .5, .68, .58, .04), RED, coll, layer=-.02, puff=.35)


def i_tulip(coll):
    piece('tl-stem', tube([(.5, .5), (.5, .94)], .05), '#2fae4a', coll, layer=.03, puff=.35)
    piece('tl-leaf', Path().M(.5, .9).C(.3, .84, .22, .66, .24, .56).C(.4, .62, .48, .74, .5, .9).Z(), LEAF, coll,
          layer=.02, puff=.35)
    P = Paint(512, 1.0, bg='#ff5a8e')
    gloss(P, .36, .4, .06, .12, .4)
    piece('tl', Path().M(.26, .2).L(.38, .3).L(.5, .12).L(.62, .3).L(.74, .2).Q(.8, .56, .5, .6).Q(.2, .56, .26, .2).Z(),
          '#ff5a8e', coll, puff=.5, decal=P.image('tl-d'))


def i_popper(coll):
    for k, (x, y, c) in enumerate(((.6, .1, SKY), (.8, .2, SUN), (.9, .42, PINK), (.72, .3, LEAF), (.46, .2, ORANGE))):
        piece(f'pp-cf{k}', rrect(x - .035, y - .02, x + .035, y + .02, .01), c, coll, layer=-.02, puff=.3)
    for k, (pts, c) in enumerate((([(.56, .4), (.66, .2), (.74, .14)], PINK), ([(.6, .44), (.8, .36), (.9, .28)], SKY))):
        piece(f'pp-st{k}', tube(curve(*pts), .03), c, coll, layer=.01, puff=.3)
    P = Paint(512, 1.0, bg=PURPLE)
    for k in range(-3, 4):
        P.stroke(Path().M(.2 + k * .2, 0).L(.6 + k * .2, 1), .07, SUN, closed=False)
    gloss(P, .3, .5, .05, .12, .35)
    piece('pp', poly([(.08, .92), (.46, .34), (.66, .54)]), PURPLE, coll, puff=.4, decal=P.image('pp-d'))


def i_castle(coll):
    for x in (.18, .82):
        piece(f'cs-roof{x}', poly([(x - .13, .36), (x, .08), (x + .13, .36)]), PURPLE, coll, layer=-.01, puff=.35)
        piece(f'cs-tower{x}', rrect(x - .11, .34, x + .11, .92, .03), PINK, coll, layer=.0, puff=.4)
    piece('cs-flag', poly([(.82, .08), (.82, .0), (.94, .04)]), SUN, coll, layer=.02, puff=.25)
    P = Paint(512, 1.0, bg='#ffb3d6')
    P.fill(Path().M(.38, 1).L(.38, .72).Q(.5, .56, .62, .72).L(.62, 1).Z(), DARK, 1)
    for x in (.36, .64):
        P.fill(rrect(x - .04, .38, x + .04, .5, .03), DARK, 1)
    p = Path().M(.24, .92).L(.24, .3)
    for k in range(4):
        x = .24 + k * .13
        p.L(x + .065, .3).L(x + .065, .38).L(x + .13, .38)
    p.L(.76, .3).L(.76, .92)
    piece('cs-wall', p.Z(), '#ffb3d6', coll, layer=.02, puff=.35, decal=P.image('cs-d'))


def i_pirateflag(coll):
    piece('pf-pole', tube([(.14, .06), (.14, .96)], .045), BROWN, coll, layer=.03, puff=.35)
    P = Paint(512, 1.0, bg=DARK)
    P.fill(disc(.5, .42, .16, .15), WHITE, 1)
    P.fill(rrect(.42, .5, .58, .62, .03), WHITE, 1)
    for x in (.44, .56):
        P.fill(disc(x, .42, .045), DARK, 1)
    for a, b in (((.26, .66), (.74, .86)), ((.74, .66), (.26, .86))):
        P.stroke(Path().M(*a).L(*b), .06, WHITE, closed=False)
    gloss(P, .3, .2, .1, .04, .3)
    piece('pf', Path().M(.16, .1).Q(.5, .02, .9, .1).Q(.84, .36, .92, .62).Q(.5, .54, .16, .62).Z(), DARK, coll, puff=.3,
          decal=P.image('pf-d'))


def i_lion(coll):
    for k in range(12):
        a = math.radians(k * 30)
        piece(f'li-mane{k}', disc(.5 + .3 * math.cos(a), .52 + .3 * math.sin(a), .15), ORANGE if k % 2 else '#e0702a', coll,
              layer=.03, puff=.45)
    P = Paint(512, 1.0, bg=SUN)
    face(P, .5, .56, .9, 'smile')
    gloss(P, .38, .28, .08, .05)
    h = piece('li', disc(.5, .52, .3), SUN, coll, puff=.5, decal=P.image('li-d'))
    two_eyes(h, .5, .44, .11, .04, coll, 'li')
    piece('li-nose', Path().ellipse(.5, .56, .06, .04), BROWN, coll, layer=on(h, .5, .56), puff=.3)


def i_train(coll):
    for x in (.28, .5, .74):
        piece(f'tr-wheel{x}', disc(x, .8, .1), DARK, coll, layer=-.04, puff=.45)
        piece(f'tr-hub{x}', disc(x, .8, .035), GREY, coll, layer=-.07, puff=.3)
    piece('tr-chimney', rrect(.24, .14, .36, .4, .03), DARK, coll, layer=.02, puff=.35)
    piece('tr-smoke', disc(.3, .08, .07), GREY, coll, layer=.03, puff=.4)
    b = piece('tr-boiler', rrect(.12, .38, .6, .74, .08), RED, coll, layer=.01, puff=.45)
    c = piece('tr-cab', rrect(.56, .22, .9, .74, .06), SKY, coll, layer=.0, puff=.4)
    piece('tr-window', rrect(.64, .3, .82, .46, .04), WHITE, coll, layer=on(c, .73, .38), puff=.25)
    piece('tr-roof', rrect(.52, .16, .94, .24, .03), DARK, coll, layer=-.01, puff=.3)
    piece('tr-front', poly([(.12, .66), (.02, .86), (.18, .86)]), SUN, coll, layer=-.01, puff=.35)


def i_robot(coll):
    piece('rb-ant', tube([(.5, .08), (.5, .22)], .03), GREY, coll, layer=.03, puff=.3)
    piece('rb-bulb', disc(.5, .07, .055), RED, coll, layer=.02, puff=.45)
    for d in (-1, 1):
        piece(f'rb-ear{d}', rrect(.5 + d * .38 - .05, .4, .5 + d * .38 + .05, .62, .03), PURPLE, coll, layer=.02, puff=.35)
    P = Paint(512, 1.0, bg='#9fd8ff')
    P.fill(rrect(.3, .66, .7, .78, .04), DARK, 1)
    for x in (.38, .46, .54, .62):
        P.fill(rrect(x - .015, .67, x + .015, .77, .0), '#9fd8ff', 1)
    gloss(P, .3, .26, .1, .05)
    h = piece('rb', rrect(.14, .22, .86, .88, .16), '#9fd8ff', coll, puff=.4, decal=P.image('rb-d'))
    for x in (.36, .64):
        piece(f'rb-eyering{x}', disc(x, .46, .09), WHITE, coll, layer=on(h, x, .46), puff=.3)
        dot_eye(f'rb-eye{x}', h, x, .46, .05, coll)


def i_dragon(coll):
    G = '#4fc08a'
    for k, (x, y) in enumerate(((.5, .12), (.66, .16))):
        piece(f'dg-horn{k}', poly([(x - .05, y + .14), (x, y), (x + .05, y + .14)]), SUN, coll, layer=.03, puff=.35)
    piece('dg-frill', Path().M(.62, .3).Q(.9, .3, .92, .6).Q(.8, .5, .7, .58).Z(), PURPLE, coll, layer=.02, puff=.35)
    P = Paint(512, 1.0, bg=G)
    P.fill(disc(.18, .6, .03, .02), DARK, 1)
    P.fill(disc(.42, .66, .07, .045), CHEEK, .5)
    P.stroke(Path().M(.1, .74).Q(.3, .82, .52, .74), .03, DARK, closed=False)
    gloss(P, .5, .3, .08, .05)
    h = piece('dg', Path().M(.06, .62).Q(.06, .5, .26, .46).Q(.36, .24, .56, .24).Q(.78, .26, .78, .54).Q(.76, .84, .5, .86)
              .L(.2, .84).Q(.06, .82, .06, .62).Z(), G, coll, puff=.5, decal=P.image('dg-d'))
    dot_eye('dg-eye', h, .5, .44, .05, coll)


def i_trex(coll):
    G = '#7bd36a'
    piece('tx-tail', Path().M(.6, .5).Q(.86, .5, .98, .82).Q(.8, .72, .62, .7).Z(), G, coll, layer=.03, puff=.45)
    for x in (.46, .62):
        piece(f'tx-leg{x}', rrect(x - .06, .66, x + .06, .94, .04), '#5fb84e', coll, layer=.02, puff=.4)
    b = piece('tx-body', Path().ellipse(.52, .56, .2, .2), G, coll, layer=.01, puff=.5)
    piece('tx-arm', tube([(.4, .56), (.32, .62)], .05), '#5fb84e', coll, layer=-.01, puff=.35)
    P = Paint(512, 1.0, bg=G)
    P.stroke(Path().M(.1, .62).L(.6, .62), .03, DARK, closed=False)
    for x in (.18, .28, .38):
        P.fill(poly([(x, .62), (x + .04, .62), (x + .02, .7)]), WHITE, 1)
    P.fill(disc(.6, .5, .07, .045), CHEEK, .5)
    h = piece('tx-head', rrect(.06, .1, .54, .44, .14), G, coll, puff=.5, decal=P.image('tx-d'))
    dot_eye('tx-eye', h, .38, .2, .04, coll)


def i_penguin(coll):
    for x in (.4, .6):
        piece(f'pg-foot{x}', Path().ellipse(x, .92, .08, .04), ORANGE, coll, layer=-.02, puff=.35)
    for d in (-1, 1):
        piece(f'pg-wing{d}', Path().ellipse(.5 + d * .3, .6, .06, .18, d * .3), DARK, coll, layer=.02, puff=.4)
    P = Paint(512, 1.0, bg=DARK)
    P.fill(Path().ellipse(.5, .62, .28, .34), WHITE, 1)
    P.fill(Path().ellipse(.5, .36, .26, .14), WHITE, 1)
    face(P, .5, .3, .8, None)
    gloss(P, .36, .14, .08, .04, .3)
    b = piece('pg', Path().ellipse(.5, .52, .3, .42), DARK, coll, puff=.5, decal=P.image('pg-d'))
    two_eyes(b, .5, .3, .09, .04, coll, 'pg')
    piece('pg-beak', poly([(.44, .38), (.56, .38), (.5, .46)]), ORANGE, coll, layer=on(b, .5, .4), puff=.3)


def i_astronaut(coll):
    piece('as-pack', rrect(.16, .5, .84, .96, .12), GREY, coll, layer=.03, puff=.35)
    P = Paint(256, 1.0, bg=WHITE)
    P.fill(rrect(.36, .3, .64, .5, .04), SKY, 1)
    P.fill(disc(.44, .4, .03), RED, 1)
    piece('as-body', rrect(.24, .6, .76, .98, .14), WHITE, coll, layer=.02, puff=.4, decal=P.image('as-bd'))
    hm = piece('as-helmet', disc(.5, .4, .3), WHITE, coll, layer=.01, puff=.5)
    P2 = Paint(512, 1.0, bg='#3b6fd0')
    P2.fill(disc(.5, .58, .22, .14), TAN, 1)
    gloss(P2, .3, .26, .14, .07, .7)
    v = piece('as-visor', Path().ellipse(.5, .4, .21, .17), '#3b6fd0', coll, layer=on(hm, .5, .4), puff=.3, decal=P2.image('as-v'),
              rough=.08, coat=1)
    two_eyes(v, .5, .46, .07, .03, coll, 'as')


def i_ladybird(coll):
    for d in (-1, 1):
        piece(f'lb-ant{d}', tube(curve((.5 + d * .06, .26), (.5 + d * .12, .12), (.5 + d * .2, .08)), .025), DARK, coll,
              layer=.03, puff=.3)
    P = Paint(256, 1.0, bg=DARK)
    face(P, .5, .45, .9, 'smile')
    h = piece('lb-head', disc(.5, .3, .15), DARK, coll, layer=.0, puff=.45)
    P2 = Paint(512, 1.0, bg=RED)
    P2.stroke(Path().M(.5, .1).L(.5, .95), .03, DARK, closed=False)
    for x, y, r in ((.32, .4, .07), (.68, .4, .07), (.3, .66, .06), (.7, .66, .06), (.5, .82, .05)):
        P2.fill(disc(x, y, r), DARK, 1)
    gloss(P2, .34, .26, .1, .05)
    b = piece('lb', disc(.5, .6, .34), RED, coll, layer=-.01, puff=.55, decal=P2.image('lb-d'))
    two_eyes(h, .5, .26, .06, .03, coll, 'lb')


# ---------------- dialogs, booth, camera and toasts ----------------
def i_picture(coll):
    b = piece('pi-frame', rrect(.06, .14, .94, .86, .08), GOLD, coll, layer=.01, puff=.35)
    P = Paint(512, 1.0, bg='#9fd8ff')
    P.fill(Path().M(0, .8).Q(.3, .4, .6, .7).Q(.8, .5, 1, .62).L(1, 1).L(0, 1).Z(), LEAF, 1)
    P.fill(disc(.74, .3, .1), SUN, 1)
    piece('pi', rrect(.16, .24, .84, .76, .03), '#9fd8ff', coll, layer=on(b, .5, .5), puff=.15, decal=P.image('pi-d'))


def i_scissors(coll):
    for d in (-1, 1):
        piece(f'sc-blade{d}', tube([(.5 - d * .1, .62), (.5 + d * .26, .06)], .08, .03), '#cfd2e8', coll,
              layer=.01 if d > 0 else 0, puff=.4, rough=.2, coat=.7)
        piece(f'sc-ring{d}', tube(ring(.5 - d * .2, .78, .12), .07), RED, coll, layer=-.01, puff=.4)
    piece('sc-pin', disc(.5, .5, .04), GREY, coll, layer=-.03, puff=.35)


def i_green(coll):
    P = Paint(256, 1.0, bg='#3ddc4c')
    gloss(P, .3, .24, .12, .06)
    piece('gr', rrect(.12, .12, .88, .88, .14), '#3ddc4c', coll, puff=.35, decal=P.image('gr-d'))


def i_target(coll):
    lay = 0.0
    for k, (r, c) in enumerate(((.42, RED), (.32, WHITE), (.22, RED), (.11, WHITE))):
        b = piece(f'tg{k}', disc(.48, .52, r), c, coll, layer=lay, puff=.3)
        lay = on(b, .48, .52)
    piece('tg-dart', tube([(.48, .52), (.86, .14)], .04), PURPLE, coll, layer=lay - .02, puff=.35)
    piece('tg-fletch', poly([(.84, .06), (.96, .04), (.94, .16), (.82, .18)]), SUN, coll, layer=lay - .03, puff=.3)


def i_film(coll):
    P = Paint(512, 1.0, bg=DARK)
    for x in [.1 + k * .16 for k in range(6)]:
        P.fill(rrect(x - .03, .08, x + .03, .16, .01), WHITE, 1)
        P.fill(rrect(x - .03, .84, x + .03, .92, .01), WHITE, 1)
    for k, c in enumerate((SKY, PINK, SUN)):
        P.fill(rrect(.06 + k * .31, .24, .3 + k * .31, .76, .03), c, 1)
    gloss(P, .3, .1, .14, .03, .3)
    piece('fm', Path().M(.04, .2).L(.96, .1).L(.96, .74).L(.04, .9).Z(), DARK, coll, puff=.25, decal=P.image('fm-d'))


def i_check(coll):
    P = Paint(512, 1.0, bg='#3ddc4c')
    gloss(P, .3, .22, .12, .05)
    b = piece('ck', rrect(.1, .1, .9, .9, .2), '#3ddc4c', coll, puff=.35, decal=P.image('ck-d'))
    piece('ck-mark', tube([(.28, .5), (.44, .66), (.74, .32)], .11), WHITE, coll, layer=on(b, .5, .5), puff=.35)


def i_down(coll):
    shaft, tip = arrow_path([(.5, .1), (.5, .9)], .22, .5)
    piece('dw', shaft, SKY, coll, layer=.01, puff=.45)
    piece('dw-tip', tip, SKY, coll, puff=.45)


def i_share(coll):
    shaft, tip = arrow_path([(.5, .62), (.5, .06)], .14, .36)
    piece('shr-arrow', shaft, SUN, coll, layer=.02, puff=.4)
    piece('shr-tip', tip, SUN, coll, layer=.02, puff=.4)
    piece('shr-tray', Path().M(.08, .5).L(.3, .5).L(.3, .7).L(.7, .7).L(.7, .5).L(.92, .5).L(.92, .94).L(.08, .94).Z(),
          PURPLE, coll, puff=.35)


def i_back(coll):
    shaft, tip = arrow_path(ring(.5, .56, .28, 24, 90, -90) + [(.2, .28)], .14, .34)
    piece('bk', shaft, SKY, coll, layer=.01, puff=.4)
    piece('bk-tip', tip, SKY, coll, puff=.4)


def i_leftright(coll):
    shaft, tip = arrow_path([(.3, .5), (.94, .5)], .14, .34)
    _, tip2 = arrow_path([(.7, .5), (.06, .5)], .14, .34)
    piece('lr', tube([(.22, .5), (.78, .5)], .14), PURPLE, coll, layer=.01, puff=.4)
    piece('lr-tip', tip, PURPLE, coll, puff=.4)
    piece('lr-tip2', tip2, PURPLE, coll, puff=.4)


def i_flip(coll):
    for k, (a0, a1, c) in enumerate(((200, 340, SKY), (20, 160, LEAF))):
        pts = ring(.5, .5, .32, 16, a0, a1)
        shaft, tip = arrow_path(pts, .11, .26)
        piece(f'fp{k}', shaft, c, coll, layer=.01, puff=.4)
        piece(f'fp-tip{k}', tip, c, coll, puff=.4)


def i_trophy(coll):
    for d in (-1, 1):
        piece(f'tp-handle{d}', tube(ring(.5 + d * .28, .32, .1, 16, 90 - d * 90 - 90, 90 - d * 90 + 90), .05), GOLD, coll,
              layer=.03, puff=.35)
    piece('tp-stem', rrect(.44, .52, .56, .76, .03), GOLD, coll, layer=.02, puff=.35)
    piece('tp-base', rrect(.26, .74, .74, .92, .05), PURPLE, coll, layer=.01, puff=.4)
    P = Paint(512, 1.0, bg=GOLD)
    P.fill(poly(star_pts(.5, .42, .14, .06)), '#fff2a8', 1)
    gloss(P, .3, .24, .06, .12, .5)
    piece('tp', Path().M(.22, .14).L(.78, .14).Q(.78, .58, .5, .6).Q(.22, .58, .22, .14).Z(), GOLD, coll, puff=.45,
          decal=P.image('tp-d'), rough=.25, coat=.6)


def i_sad(coll):
    P = Paint(512, 1.0, bg=SUN)
    face(P, .5, .5, 1, 'frown')
    gloss(P, .36, .24, .12, .06)
    f = piece('sd', disc(.5, .5, .4), SUN, coll, puff=.6, decal=P.image('sad-d'))
    two_eyes(f, .5, .42, .12, .055, coll, 'sad')
    piece('sd-tear', Path().M(.64, .5).Q(.7, .6, .66, .66).Q(.6, .7, .6, .62).Q(.6, .56, .64, .5).Z(), SKY, coll,
          layer=on(f, .63, .6), puff=.4, rough=.1, coat=1)


def i_globe(coll):
    P = Paint(512, 1.0, bg=SKY)
    for path in (Path().M(.2, .3).Q(.34, .16, .5, .24).Q(.46, .4, .32, .44).Q(.2, .5, .2, .3).Z(),
                 Path().M(.56, .5).Q(.76, .44, .82, .6).Q(.76, .8, .6, .78).Q(.5, .66, .56, .5).Z(),
                 Path().ellipse(.7, .24, .08, .05), Path().ellipse(.3, .72, .07, .06)):
        P.fill(path, LEAF, 1)
    gloss(P, .34, .26, .12, .06)
    piece('gb', disc(.5, .5, .4), SKY, coll, puff=.55, decal=P.image('gb-d'))


def i_trash(coll):
    piece('tr2-handle', tube(ring(.5, .14, .08, 12, 180, 360), .04), GREY, coll, layer=.02, puff=.3)
    piece('tr2-lid', rrect(.16, .14, .84, .26, .04), '#8f86c2', coll, layer=-.01, puff=.35)
    P = Paint(512, 1.0, bg=LILAC)
    for x in (.36, .5, .64):
        P.fill(rrect(x - .02, .1, x + .02, .9, .01), '#a69dd6', 1)
    gloss(P, .3, .26, .05, .14, .4)
    piece('tr2', Path().M(.22, .24).L(.78, .24).L(.72, .92).L(.28, .92).Z(), LILAC, coll, puff=.4, decal=P.image('tr2-d'))


def i_moviecam(coll):
    for x in (.3, .56):
        piece(f'mc-reel{x}', disc(x, .2, .14), DARK, coll, layer=.03, puff=.4)
        piece(f'mc-hub{x}', disc(x, .2, .04), GREY, coll, layer=.0, puff=.3)
    piece('mc-lens', poly([(.72, .52), (.96, .38), (.96, .86), (.72, .72)]), DARK, coll, layer=.02, puff=.35)
    P = Paint(512, 1.0, bg=PURPLE)
    P.fill(disc(.2, .3, .06), RED, 1)
    gloss(P, .3, .24, .12, .05)
    piece('mc', rrect(.06, .36, .76, .88, .1), PURPLE, coll, puff=.4, decal=P.image('mc-d'))


def i_pin(coll):
    piece('pn2-needle', tube([(.46, .56), (.14, .9)], .035, .012), GREY, coll, layer=.03, puff=.3, rough=.2, coat=.7)
    piece('pn2-base', Path().ellipse(.54, .48, .2, .08, -.8), RED, coll, layer=.01, puff=.35)
    P = Paint(256, 1.0, bg=RED)
    gloss(P, .36, .3, .1, .06, .55)
    piece('pn2', disc(.66, .34, .2), RED, coll, puff=.55, decal=P.image('pn2-d'), rough=.25, coat=.7)


def i_monkey(coll):
    B = '#a8744a'
    for d in (-1, 1):
        piece(f'mk2-ear{d}', disc(.5 + d * .38, .42, .1), B, coll, layer=.03, puff=.4)
        piece(f'mk2-earin{d}', disc(.5 + d * .38, .42, .05), TAN, coll, layer=.02, puff=.3)
    P = Paint(512, 1.0, bg=B)
    P.fill(Path().ellipse(.5, .58, .3, .3), TAN, 1)
    face(P, .5, .58, .9, 'smile')
    gloss(P, .36, .2, .1, .05)
    h = piece('mk2', disc(.5, .5, .36), B, coll, puff=.5, decal=P.image('mk2-d'))
    for d in (-1, 1):
        piece(f'mk2-hand{d}', Path().ellipse(.5 + d * .15, .42, .14, .1, d * .3), '#c98d5a', coll, layer=on(h, .5 + d * .15, .42) - .02,
              puff=.45)


SPRITES = {
    # moves
    'yoyo': i_yoyo, 'racecar': i_racecar, 'sparkler': i_sparkler, 'heart': i_heart, 'coaster': i_coaster,
    'wave': i_wave, 'discoball': i_discoball, 'ferris': i_ferris, 'elephant': i_elephant, 'pudding': i_pudding,
    'shaky': i_shaky, 'dancer': i_dancer, 'ghost': i_ghost, 'tumbler': i_tumbler, 'firecracker': i_firecracker,
    'boom': i_boom, 'leaves': i_leaves, 'ufo': i_ufo, 'shades': i_shades, 'hero': i_hero, 'tv': i_tv,
    'carousel': i_carousel, 'domino': i_domino, 'parachute': i_parachute, 'comet': i_comet, 'masks': i_masks,
    'feet': i_feet, 'slot': i_slot, 'firework': i_firework,
    # looks
    'rainbow': i_rainbow, 'candy': i_candy, 'bubbles': i_bubbles, 'pencil': i_pencil, 'nightcity': i_nightcity,
    'coin': i_coin, 'bridge': i_bridge, 'wavy': i_wavy, 'unicorn': i_unicorn, 'lollipop': i_lollipop,
    'flame': i_flame, 'icecube': i_icecube, 'galaxy': i_galaxy, 'donut': i_donut, 'tiger': i_tiger,
    'melon': i_melon, 'melting': i_melting, 'volcano': i_volcano, 'gem': i_gem, 'choco': i_choco,
    'longneck': i_longneck,
    # scenes
    'sun': i_sun, 'fish': i_fish, 'sunset': i_sunset, 'snowman': i_snowman, 'tulip': i_tulip, 'popper': i_popper,
    'castle': i_castle, 'pirateflag': i_pirateflag, 'lion': i_lion, 'train': i_train, 'citydusk': i_citydusk,
    'robot': i_robot, 'dragon': i_dragon, 'trex': i_trex, 'penguin': i_penguin, 'astronaut': i_astronaut,
    'ladybird': i_ladybird,
    # dialogs, booth, camera, toasts
    'picture': i_picture, 'scissors': i_scissors, 'green': i_green, 'target': i_target, 'film': i_film,
    'check': i_check, 'down': i_down, 'share': i_share, 'back': i_back, 'leftright': i_leftright, 'flip': i_flip,
    'trophy': i_trophy, 'sad': i_sad, 'globe': i_globe, 'trash': i_trash, 'moviecam': i_moviecam, 'pin': i_pin,
    'monkey': i_monkey,
}


# three groups, one .blend each (render_2d writes one per module), so no file passes check.py's 25 MB
GROUPS = {'moves': list(SPRITES)[:29], 'looks': list(SPRITES)[29:50], 'more': list(SPRITES)[50:]}


def sprites(group='moves'):
    return [icon(k, SPRITES[k]) for k in GROUPS[group]]
