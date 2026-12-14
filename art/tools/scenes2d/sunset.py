"""Sunset: dark palm, sailing boat, dusk cloud (PALM_DARK, BOAT, CLOUD)."""
import fw
from fw import Path, inflate, toy, Paint
from scenes2d.kit import tube, part, sprite
from scenes2d import common

SCENE = 'sunset'


def boat(coll):
    S = Paint(512, 1, bg='#ffe2bf')
    S.fill(Path().ellipse(.55, .2, .2, .25), '#fff8ea', soft=.12)
    part('boat-sail', Path().M(.53, .1).Q(.72, .35, .87, .69).L(.53, .69).Z(), None, 1, coll, layer=.02, puff=.25,
         mat=toy('sail-m', '#ffe2bf', rough=.5, image=S.image('sail-decal')))
    J = Paint(512, 1, bg='#ff6f8e')
    J.fill(Path().ellipse(.42, .3, .12, .2), '#ffa6c4', soft=.1)
    part('boat-jib', Path().M(.47, .2).Q(.36, .45, .2, .69).L(.47, .69).Z(), None, 1, coll, layer=.02, puff=.25,
         mat=toy('jib-m', '#ff6f8e', rough=.5, image=J.image('jib-decal')))
    inflate('boat-mast', tube([(.5, .06), (.5, .76)], .03), toy('mast', '#5a2a4a', rough=.5), 1, layer=.03, puff=.25, coll=coll)
    H = Paint(512, 1, bg='#5e2c62')
    H.fill(Path().ellipse(.5, .74, .45, .03), '#a8579a', soft=.03)
    part('boat-hull', Path().M(.09, .72).L(.91, .72).Q(.86, .86, .76, .9).L(.24, .9).Q(.14, .86, .09, .72).Z(), None, 1, coll,
         puff=.4, mat=toy('hull-m', '#5e2c62', image=H.image('hull-decal')))
    part('boat-flag', Path().M(.5, .04).L(.6, .07).L(.5, .1).Z(), '#ffd23f', 1, coll, layer=.025, puff=.15)


def sprites():
    return [
        sprite(SCENE, 'PALM_DARK', 'palm-dark', 1.3, common.palm_dark, anchor=(.5, 1), px=1024, ground=True),
        sprite(SCENE, 'BOAT', 'boat', 1, boat, anchor=(.5, .9), faces='right'),
        sprite(SCENE, 'CLOUD', 'cloud-dusk', .62, lambda c: common.cloud('dusk', c), variant='dusk'),
    ]
