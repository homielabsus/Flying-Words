# Flying Words art

New art for the characters of Flying Words, made in Blender. This folder holds
the files, the scripts that make them, and `manifest.json`, which describes
every file exactly so the page can use it. The page (`index.html`) uses the art
step by step (see `DESIGN.md`): the UI icons and mascot in `ui/`, all 16 2D
scenes, all 11 3D worlds and the letter looks.

- Blender: **5.2.3 LTS**, Cycles (OptiX) for the 2D sprites, tiles and posters.
- Everything is made by scripts in `tools/`. Nothing is drawn by hand, so any
  change is a script edit and a re-run.
- Status: **done**. The style frame (`previews/style-frame.png`) was
  approved; all 16 2D scenes, all 11 3D worlds and all letter looks are
  made, and `tools/check.py` passes. Each scene and world has a contact sheet
  in `previews/`, each tile a 3×3 proof in `previews/looks/`, and
  `previews/looks/ramps.png` stacks the six ramps.
- Folder names: 2D scenes and 3D worlds use the ids in `index.html`
  (`sea`, `robots3d`, ...), so `3d/robots3d/robot.glb`.
- **Design reference: [`DESIGN.md`](DESIGN.md)** is the locked Toy Box design
  system (palette and word-colour rule, character template, backgrounds,
  icons, logo, UI, composition, loading budget). All batch work follows it.

## The style: "soft 3D toy"

- **2D sprites** are built by the *inflate* modeller in `tools/fw.py`. Each
  part of today's Canvas drawing (body, fin, tail, stripe, eye...) keeps its
  outline from `index.html`, and is filled and puffed up like a balloon
  (height = `puff * sqrt(u)`, with `u` from a Poisson solve over the shape, so
  a disc becomes a half ball). Eyes are real spheres. Bold marks such as stripes
  are pressed parts or painted decals. The result keeps today's silhouette,
  proportions, box (`ar`) and anchor, so a new sprite can replace an old one
  where it stands.
- **Materials**: Principled BSDF only. Satin vinyl, roughness 0.35-0.5, a
  light clear coat. No fur, scales or noise.
- **Light**, the same in every render: a soft key from the top, slightly left;
  a warm soft fill from the right; two gentle rims from behind; a pale ambient
  world, which gives the soft occlusion in Cycles. Nearly frontal, because the
  page mirrors sprites.
- **Outline**: ink `#1b1b3a`. Around the outside of each sprite, 2.25 % of the
  sprite's long side (a dilation pass on the alpha, so it is even all round).
  Inside, where parts overlap, thin 0.9 % Freestyle lines. A part sprite
  (a tail, a wing) gets the same outline in screen pixels as its body.
- **Joints**: where a part swings, the body ends in a rounded stalk around
  the part's pivot, and the part's root is the other half of that circle,
  hidden under the body. The body's outline is left open over the root
  (`joint` in the scene script), so body and part read as one piece at
  every angle of the swing (the fish tail swings ±.35 rad).
- **Colour**: Standard view transform, transparent film, no ground shadow.
  Main colours are kept from the code.
- **3D**: the same materials, without outlines. Plain material colours (no
  textures) in the GLBs; emission for lights, screens and eyes.
- **3D colours follow the page**: the page renders with three.js' default
  linear output and plain hex colours (`K.flat(0x23c9b6)`), so the exporter
  writes each material colour as its sRGB value. A GLB colour then shows the
  same hex on the page as today's primitives, with no change to the renderer.
  (If the page ever sets `renderer.outputEncoding = THREE.sRGBEncoding`, the
  export step `page_colours()` in `tools/export_3d.py` should be dropped.)
  Metalness is kept low because the page has no environment map.

## How to re-render

All commands run from the repository root. `blender` is
`"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"` here.

```
blender -b --factory-startup -P art/tools/style_frame.py
```

builds the three style-frame pieces (fish, robot, chocolate tile) and
composes `art/previews/style-frame.png`. The scripts it runs can also be run
one by one:

| Script | Makes |
|---|---|
| `tools/render_2d.py -- <scene>` | builds `blender/2d-<scene>.blend`, renders `2d/<scene>/*.webp`, updates `manifest.json` |
| `tools/export_3d.py -- <world>` | builds `blender/3d-<world>.blend`, exports `3d/<world>/*.glb`, renders the poster and preview |
| `tools/render_looks.py -- <look>` | renders `looks/<look>-tile.webp` or `-ramp.webp` and its 3×3 proof sheet |
| `tools/check.py` | validates `manifest.json` against the files, `index.html` and the budgets, prints the budget table; exits 1 on a problem |
| `tools/render_2d.py -- ui_icons` (and `ui_icons_looks`, `ui_icons_more`) | renders the UI icons in `ui/icons/`, drawn in `scenes2d/ui_icons.py` in three groups, one `.blend` each (the first 33 and the mascot are in `scenes2d/test_sea.py`); restore `manifest.json` afterwards |
| `tools/backplates.py [scenes]` (in Blender) | each 2D scene's calm `backplate.webp` and `ground-tile.webp` (Under the Sea's are made by `test_sea_bg.py`) |
| `tools/disk_packs.py` | `2d/<scene>/pictures.js`, `3d/<world>/models.js` and `looks/pictures.js`, the pictures, models or look tiles as data for a page opened from disk; run it after changing a file in `2d/`, `3d/` or `looks/` |
| `node tools/stage3d.js [worlds]` | photographs each 3D world's stage, models on and word hidden, at the two sizes `design_check.py` measures, into `previews/stage3d/` (Node 22+ and Chrome); run it after changing a 3D world |
| `tools/icon_rules.py [skip...]` | prints the CSS that maps each UI emoji to its icon, for the Toy Box style block in `index.html` |
| `tools/design_check.py` | `DESIGN.md` conditions 1 and 3: each scene's word hues against its backplate (a 3D world's: its `stage3d.js` photographs), and the download budget of the art `index.html` uses; exits 1 on a failure |
| `tools/viewer.html` | loads any GLB with three@0.128.0 and plays its clips (`?f=3d/robot/robot.glb`) |

(`blender -b --factory-startup -P <script> -- <args>`. `check.py` needs no
Blender: run it with any Python 3, e.g. Blender's own
`"C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" art/tools/check.py`.)

Everything, in order: `render_2d.py -- <scene>` for each scene,
`export_3d.py -- <world>` for each world (about a minute each),
`render_looks.py` with no arguments (all tiles and ramps, under a minute),
then `check.py`.

The 3D worlds are built by `tools/worlds3d/<world>.py` on a small kit
(`tools/worlds3d/kit3d.py`): the page's own shapes (blob, block, spike, pole,
torus, dome, flat wing outlines, `eyes`, joint `chain`s) at the code's sizes,
colours and pivots, and `clip()`, which samples a pose function once per
frame and keys only the nodes and channels that move.

In the game, `GLB` in `index.html` reads a world's GLBs (meshes and plain
colours only, so it needs no GLTFLoader) and dresses the world the code
built: each model part is hung on the page shape with the same rest place,
size and colour, and that shape is hidden. The code's `step(t)` still moves
everything, so the models' own clips are not played in the game; they are
for `tools/viewer.html`. A model that can't be matched leaves the page's
shapes showing.

## Inventory (read from `index.html`)

### 2D models: 79 keys, 16 scenes

`model(key, ar, draw, ax, ay)`: a drawing in a box 1 wide and `ar` tall;
`(ax, ay)` lands on the spot where it is placed. The new sprite keeps the
same box and anchor.

| Scene | Models (key: ar, anchor; variants) |
|---|---|
| Sunny Sky (`sky`) | sun-rays 1; sun-face 1; cloud .62 (day, day-face); hot-air 1.4; bird .8 (blue, red) + bwing .6 @(.15,.85); tree 1.25 @(.5,1) (green, deep) |
| Outer Space (`space`) | moonlet 1; planet .66; ufo .72; rocket 1.9 (flame drawn by code) |
| Under the Sea (`sea`) | fish .66 (clown, tang, yellow, pink) + tail 1 @(1,.5); crab .7; jelly .78; coral 1 @(.5,1) (pink, orange, purple); starfish 1 (orange, pink); shell .85; bubble 1 |
| Rainbow (`rainbow`) | heart .92 (pink, red, purple); cloud (pink, pink-face) |
| Sunset (`sunset`) | palm-dark 1.3 @(.5,1); boat 1 @(.5,.9); cloud (dusk) |
| Snow Day (`snow`) | pine 1.3 @(.5,1) (near, far); cabin .9 @(.5,.9); snowman 1.4 @(.5,1); penguin 1.2 @(.5,.97); flake 1 |
| Flower Garden (`garden`) | daisy 1; tulip 1.05 @(.5,1) (red, pink, yellow, purple); sunflower 1; cosmos 1 (pink, coral, lilac; sky unused); fmn 1 (blue, white, pink); leaf .42 @(0,.5); petal .6; bee .8 + bee-wing 1 @(.1,.9); wing 1.05 @(0,.5) (pink, blue, orange; purple unused) + bfly-body 1.9; cloud (day) |
| Dino Land (`dino`) | volcano .62 @(.5,1); bronto .72 @(.5,.98); ptero .62 @(.45,.42) + ptero-wing .9 @(.1,.86); tricera .66 @(.5,.97); egg 1.25 @(.5,.97) (blue, pink, mint); palm 1.3 @(.5,1); fern .8 @(.5,.97) |
| Candyland (`candy`) | cane 2.1 @(.26,.98); gum .85 @(.5,.95) (red, green, purple, orange); lolli 1 (pink, rainbow, mint); wrap .5 (pink, blue, yellow); donut 1; cupcake 1.15; icecream 1.7; cloud (candy) |
| Party Time (`party`) | balloon 1.3 (red, yellow, blue, green, orange, pink, purple); flag 1.1 @(.5,.05) (red, yellow, blue, green, white, pink); gift 1.05 @(.5,1) (pink, blue, green, purple) |
| Magic Castle (`magic`) | moon 1; castle .95 @(.5,.95); fairy 1.1 + fairy-wing 1 @(0,.55) |
| Pirate Cove (`pirate`) | ship 1 @(.5,.84); chest .85 @(.5,.97); parrot .8 + parrot-wing .7 @(.15,.85); crab and palm-dark (shared); gulls are `bird` blue |
| Safari (`safari`) | acacia .8 @(.5,1); giraffe 1.5 @(.45,.995); elephant .84 @(.5,.96); lion .78 @(.5,.995); monkey 1.25 @(.5,.03); birds are `bird` red |
| Spooky Night (`spooky`) | moon (shared); ghost 1.15 (smile, boo); haunt 1.15 @(.5,1); pumpkin .9 @(.5,.96); cat 1 @(.5,.96); cloud (night); spooky tree and bat drawn by code each frame (`spookyTree()`, `bat()`) |
| Movie Night (`cinema`) | popcorn 1.2 @(.5,.97); clap .72 @(.5,.97) + clap-arm .16 @(.03,.5) |
| Choo-Choo Train (`train`) | engine .8 @(.5,1.05); wagon .8 @(.5,1.05) (yellow, green, purple); wheel 1 (spins); tree, cloud, bird (shared) |

Part placements in the code (relative to the body, in body widths `s`):

| Pair | Placement |
|---|---|
| FISH + FISH_TAIL | tail `s*.32` wide, anchor (1,.5) at (-.4, -.01), behind; wags ±.35 rad |
| BIRD + BIRD_WING | wing `s*.6` at (-.02, -.02), behind, rot -.15, flaps by `sy` |
| BEE + BEE_WING | wings `s*.55` at (.02, -.12) behind (rot .2) and (.1, -.12) in front, flap by `sy` |
| WING + BFLY_BODY | one wing `s` wide drawn twice (`sx` ±f) about the centre; body `s*.4` at (0, .12) |
| PTERO + PTERO_WING | far wing `.8 s` at (.1, -.06), alpha .75; near wing `.95 s` at (-.025, -.02); both `sx` -1 |
| FAIRY + FAIRY_WING | wing `.83 s` at (-.067, -.067), behind, `sx` ±f |
| PARROT + PARROT_WING | wing `s*.62` at (-.02, -.04), in front, flaps by `sy` |
| CLAP + CLAP_ARM | arm `s` wide, anchor (.03,.5) at (-.45, -.62), opens by `rot` |
| ENGINE/WAGON + WHEEL | wheels `2r s` at ((wx-.5) s, -r s), spin by `rot` |

### 3D worlds: 11

| World | Characters and main props (size in scene units, from the code) | What they do in `step(t)` |
|---|---|---|
| Space Ride 3D (`space3d`) | rocket ~6 long; flying saucer ~4.4 wide; planets r 9-15 | rocket loops; saucer wobbles and spins; planets drift |
| Neon Sunset 3D (`neon3d`) | car ~6 long, ~2 tall; palm 8-11 tall | car sways and bobs; palms scroll |
| Block World 3D (`blocks3d`) | chick ~2.7, pig, sheep, cow ~2.9; tree ~5-6; flower; boat ~3.5 | pets walk and hop; legs swing; boat sails |
| Robot Disco 3D (`robots3d`) | robot ×3 colours, **5.2 tall** to the antenna tip (4.4 to the head top), ~2.6 wide; glitter ball r 1.25 | dance in place: hop, sway, arm poses, leg kicks, blink; one spins every 8 beats |
| Dragon Sky 3D (`dragon3d`) | dragon ~25-30 long, wingspan ~16; castle on a floating island, towers ~11 | flies a loop, flaps, roars fire; isles bob |
| Dino Valley 3D (`dino3d`) | T-rex ~6 tall; long-neck ~11-13; triceratops ~3.5; pterodactyl wingspan ~10; egg ~2.3 | T-rex stomps and roars; long-neck dips and chews; trike walks; ptero circles; egg hatches |
| Coral Reef 3D (`reef3d`) | clownfish ~1.5-2; tang; puffer ~2.4; turtle ~3.8; whale ~15; octopus ~2.8; jellyfish ~3.5 wide; crab ~1.6; submarine ~6.8 | fish school swims; puffer breathes; turtle loops; whale crosses; octopus waves; jellies pulse; crab scuttles |
| Penguin Party 3D (`snow3d`) | penguin ~2.2; polar bear ~5; seal ~2; snowman ~6 | penguins skate, spin, slide; bear waves; seal juggles |
| Moon Buddies 3D (`moon3d`) | astronaut ~3.5; green alien ~2; rover ~2.5 tall; lander ~5; Earth r 15 | astronaut bounds; aliens pop up; rover drives; Earth turns |
| Unicorn Land 3D (`unicorn3d`) | unicorn ~5 tall; winged unicorn, wingspan ~13; bunny ~1.5 | gallop; fly; hop |
| Bug Garden 3D (`garden3d`) | ladybird ~2 wide; bumblebee ~2.5; caterpillar ~10 long; butterfly ~3.4 wide; snail ~2.5 | walk, figure-eight flight, crawl, flutter |

These sizes are estimates from the code's primitives. The exported heights
are measured and recorded in `manifest.json` (`height`).

### Letter looks

Tiles (`makeTile()`, 96 px today, shown at `.46em` and up): glitter, stars
(galaxy), sprinkles, tiger, seeds (melon), goo (slime), lava, gems (diamond),
bar (chocolate), scales (dino). Gradient looks to get ramps: chrome (and its
gold variant), movie-star gold, ice, diamond, bubble gum.

## Changes from the brief, and why

- The robot is **5.24** units tall (antenna tip; head top 4.4), not about 3:
  that is the size of today's robot in `def3D('robots3d')`.
- The blue tang has aqua fins and tail and light-blue spots instead of the
  code's yellow tail and dark patch, which together read as a well-known film
  fish. The clownfish has two bands outlined in dark orange (not black) on a
  round body.
- The bat is not an unused model: `bat()` draws it every frame in Spooky
  Night (its wings are a path). It is made as a body plus a wing part.
- The robot has one head design (rounded box with a screen face) for all
  three variants; today's kinds differ in head shape and antennae. The
  variants differ by colour, as the brief asks.

- **2D**
  - The Flower Garden scene is **536 KB**, over the "about 400 KB" per
    scene: it has 26 files, and nine of them are the 1024 px flowers the
    brief asks for (daisy, sunflower, four tulips, three cosmos). Every sprite
    is inside its own budget, and all 2D art together is 2.1 MB of 4 MB.
  - Not made, because the code never draws them: the cosmos `sky` variant and
    the butterfly wing `purple` variant.
  - The pirate ship's flag carries a star, not a skull: the cove is friendly.
  - The sea bubble is 128 px, not 512: it is a small, plain ring.
  - Drawn straight onto the canvas today, not with `model()`, and made as
    sprites anyway so the page can switch to them: `BAT` + `BAT_WING`
    (Spooky Night) and `SPOOKY_TREE`.
- **3D**
  - Only the characters are exported. Scenery (planets, palms, trees, the
    castle island, volcano, igloo, lander, flowers, mushrooms ...) stays as
    the code draws it today; each world's poster shows the characters on its
    sky colours.
  - Characters keep the code's units. The page scales some of them when it
    places them, so their GLBs are left at scale 1: the Block World pets
    (1.5), the jellyfish (1.35) and the bumblebee (1.25).
  - The neon car is built facing +z like every other character (the code's
    car faces the other way and is turned by the code).
  - The dragon is one GLB: the head and a chain of 30 body beads
    (`bead-0` ... `bead-29`) that the `fly` clip waves; the code's path
    following can drive the same beads instead. 30 beads (not the code's 36)
    keep it under 400 KB.
  - Optional parts are child nodes the page shows one at a time: the penguin's
    extras `extra-mohawk`, `extra-scarf`, `extra-cap`, `extra-cheeks`; the
    alien's `eyes-one` / `eyes-two`. The GLBs carry all of them, visible.
  - The unicorn herd's mane colours are variants `var-pink`, `var-blue`,
    `var-sun`, each with a `-2` partner for the alternate beads
    (`var-pink-2` ...). The bunny's fur is `var-white` / `var-tan` /
    `var-grey`, the ladybird's shell `var-red` / `var-orange`, the
    butterfly's wings `var-orange` / `var-blue` / `var-pink`, the jellyfish
    `var-pink` / `var-blue` / `var-lilac`.
  - Clips play in place; the page keeps moving each character along its path.
- **Letter looks**
  - Six tiles are transparent (tiger, dino, glitter, galaxy, sprinkles,
    melon): the shapes and their soft shadows sit on the page's own gradient.
    Four are opaque and cover it (chocolate, lava, slime, diamond), because
    their ground is part of the material.
  - The ramps are rendered from a round bar of each material in a procedural
    studio sky (no HDRI was downloaded) with one long softbox for the gloss
    streak. The bubble gum ramp is pink; the CSS one takes each letter's hue.

## Notes for the page

- New sprites keep each model's box, `ar` and anchor. A sprite is drawn with
  `drawImage` at the same place and size as today's cached canvas. If a
  drawing plus its outline would not fit in the box, the whole drawing is
  scaled about its anchor until it does (so the anchor never moves).
- Part sprites that pivot at an edge (the fish tail at (1, .5)) may be cut
  off at that edge: it sits behind the body.
- Part sprites are rendered at the same pixel density as their body (the
  fish tail is `.32` of the body, so 164 px for a 512 px body).
- The robot GLB holds its three colour variants as materials `var-teal`,
  `var-orange`, `var-pink` (body) and `var-*-trim`. three.js only loads
  materials that a mesh uses, so each one is also on a tiny swatch mesh under
  the node `variants`, which the page hides. Swap a variant by giving every
  mesh whose material is `var-teal` / `var-teal-trim` the matching
  `var-pink` / `var-pink-trim` (see `tools/viewer.html`).
- Robot nodes the page may drive: `robot` (root, never animated), `bounce`
  (the hop and sway), `torso`, `head`, `arm-L/R`, `forearm-L/R`, `leg-L/R`,
  `eye-L/R` (blink). The materials `led`, `bulb` and `eye` are separate, so
  the code can still flash them on the beat. The code's every-8-beats spin
  can stay in code (turn `robot`).
- `tools/viewer.html`: serve `art/` with any static server and open
  `tools/viewer.html?f=3d/robots3d/robot.glb`. It uses three@0.128.0, the
  page's lights and linear output, plays the clips, swaps variants, and lists
  any console warning (`window.fwReport`).
