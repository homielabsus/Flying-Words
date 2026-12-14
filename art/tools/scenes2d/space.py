"""Outer Space: moonlet, planet, UFO, rocket (MOONLET, PLANET, UFO, ROCKET).
The rocket's flame stays in code (it flickers)."""
import math
import bpy
import fw
from fw import Path, inflate, toy, ball, Paint
from scenes2d.kit import eye, eyes, face_decal, tube, curve, part, sprite, on

SCENE = 'space'


def moonlet(coll):
    P = Paint(1024, 1, bg='#b9c3e8')
    P.fill(Path().ellipse(.4, .38, .3, .3), '#f2f6ff', soft=.2)
    P.fill(Path().ellipse(.62, .66, .34, .28), '#8d97c9', .8, soft=.2)
    for x, y, r in ((.36, .4, .08), (.62, .32, .05), (.6, .62, .1), (.38, .68, .05)):
        P.fill(Path().ellipse(x + r * .15, y + r * .15, r, r), '#eef2ff', .7, soft=.02)
        P.fill(Path().ellipse(x, y, r, r), '#8790c2', .75, soft=.02)
    part('moonlet', Path().ellipse(.5, .5, .44, .44), None, 1, coll, puff=.6,
         mat=toy('moonlet-m', '#b9c3e8', rough=.5, image=P.image('moonlet-decal')))


def torus(name, R, r, loc, rx, rz, mat, coll):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=16,
                                     location=loc, rotation=(rx, 0, rz))
    o = bpy.context.active_object
    o.name = name
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    o.data.materials.append(mat)
    o.data.shade_smooth()
    return o


def planet(coll):
    ar = .66
    P = Paint(1024, ar, bg='#ff6f91')
    P.fill(Path().ellipse(.36, .2, .26, .2), '#ffb86b', soft=.14)
    P.fill(Path().ellipse(.66, .52, .24, .18), '#9b4dff', soft=.14)
    for y in (.22, .3, .45):
        P.fill(Path().ellipse(.5, y, .3, .022, -.1), '#ffffff', .25, soft=.01)
    face_decal(P, .5, .37, .055, ink='#4a1240')
    body = part('planet', Path().ellipse(.5, .36, .25, .25), None, ar, coll, puff=.95,
                mat=toy('planet-m', '#ff6f91', image=P.image('planet-decal')))
    eyes(body, .5, .35, .055, coll, r=.042)
    # the ring: a real torus, tilted so it passes behind the top and in front of the bottom
    ring = toy('planet-ring', '#ffe3a3', rough=.35, coat=.5)
    torus('planet-ring', .45, .028, (.5, 0, -.36), math.radians(14.5), 0, ring, coll).rotation_euler[1] = -.28


def ufo(coll):
    ar = .72
    P = Paint(1024, ar, bg='#b7bfdc')
    P.fill(Path().ellipse(.5, .36, .44, .07), '#f4f6ff', soft=.06)
    P.fill(Path().ellipse(.5, .5, .46, .05), '#6d7598', .8, soft=.04)
    saucer = part('ufo-saucer', Path().ellipse(.5, .43, .46, .12), None, ar, coll, puff=.45,
                  mat=toy('ufo-m', '#b7bfdc', rough=.3, metal=.2, image=P.image('ufo-decal')))
    for k, x in enumerate((.18, .34, .5, .66, .82)):
        y = .43 + .07 * (1 - ((x - .5) / .46) ** 2) ** .5
        ball(f'ufo-light{k}', (x, on(saucer, x, y) - .005, -y), .03,
             toy(f'ufo-l{k}', ('#ffd23f', '#ff7ad9', '#7ffcff')[k % 3], rough=.3, emit=('#ffd23f', '#ff7ad9', '#7ffcff')[k % 3], emit_strength=.8), coll)
    # an open cockpit: a rim, and the little pilot waving out of it
    part('ufo-rim', Path().ellipse(.5, .35, .2, .055), '#7ffcff', ar, coll, layer=.02, puff=.4, rough=.25)
    green = toy('alien', '#7ee05a', rough=.4)
    head = part('ufo-alien', Path().ellipse(.5, .24, .1, .1), None, ar, coll, layer=.04, puff=.8, mat=green)
    for d in (-1, 1):
        inflate(f'ufo-ant{d}', tube(curve((.5 + d * .04, .17), (.5 + d * .06, .1), (.5 + d * .09, .07)), .016),
                green, ar, layer=.05, puff=.25, coll=coll)
        ball(f'ufo-ant-tip{d}', (.5 + d * .09, 0, -.065), .022, toy('ufo-tip', '#ff7ad9', rough=.3), coll)
    eyes(head, .5, .23, .036, coll, r=.03)


def rocket(coll):
    ar = 1.9
    body = Path().M(.5, .05).C(.82, .25, .78, .95, .7, 1.4).L(.3, 1.4).C(.22, .95, .18, .25, .5, .05)
    P = Paint(1024, ar, bg='#f4f6ff')
    P.fill(Path().M(0, 0).L(1, 0).L(1, .36).Q(.5, .42, 0, .36).Z(), '#ff4d6d')
    P.fill(Path().ellipse(.7, .9, .14, .6), '#c3c9e3', .8, soft=.1)
    for y in (1.05, 1.2):
        P.fill(Path().M(0, y).L(1, y).L(1, y + .035).L(0, y + .035).Z(), '#ff4d6d', .9)
    red = toy('rocket-fin', '#ff5a6a', rough=.4)
    for d in (-1, 1):
        part(f'rocket-fin{d}', Path().M(.5 + d * .18, .92).Q(.5 + d * .47, 1.12, .5 + d * .45, 1.55)
             .Q(.5 + d * .35, 1.5, .5 + d * .22, 1.42).Z(), None, ar, coll, layer=.04, puff=.35, mat=red)
    hull = part('rocket', body, None, ar, coll, puff=.75, mat=toy('rocket-m', '#f4f6ff', rough=.35, image=P.image('rocket-decal')))
    part('rocket-nozzle', Path().M(.34, 1.38).L(.66, 1.38).L(.62, 1.5).Q(.5, 1.53, .38, 1.5).Z(), '#8a90b0', ar, coll,
         layer=.03, puff=.3, rough=.3)
    s = on(hull, .5, .62)
    part('rocket-porthole', Path().ellipse(.5, .62, .15, .15), '#ffd23f', ar, coll, layer=s - .005, puff=.25, rough=.3)
    G = Paint(256, ar, bg='#5ab8ec')
    G.fill(Path().ellipse(.46, .58, .08, .07), '#c8f4ff', soft=.05)
    face_decal(G, .5, .63, .035, ink='#14324f')
    glass = part('rocket-glass', Path().ellipse(.5, .62, .11, .11), None, ar, coll, layer=s - .03, puff=.3,
                 mat=toy('rocket-glass-m', '#5ab8ec', rough=.15, coat=.9, image=G.image('rocket-glass-decal')))
    eyes(glass, .5, .61, .035, coll, r=.028)


def sprites():
    return [
        sprite(SCENE, 'MOONLET', 'moonlet', 1, moonlet),
        sprite(SCENE, 'PLANET', 'planet', .66, planet),
        sprite(SCENE, 'UFO', 'ufo', .72, ufo),
        sprite(SCENE, 'ROCKET', 'rocket', 1.9, rocket, faces='up'),
    ]
