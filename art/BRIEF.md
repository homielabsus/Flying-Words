# Brief: redesign the Flying Words characters in Blender

You are working in my local clone of **homielabsus/Flying-Words**, with Blender installed. Flying Words is a kids' web page in one file, `index.html`: a typed word flies across a stage in front of a "scene". Today every character on the stage is drawn by code: flat Canvas 2D paths for the 2D scenes, and three.js primitives (balls, boxes, cones) for the 3D worlds. They look fine but not good enough. **Your job is to make new, nicer art for them in Blender.**

**Your job is only to make the art.** Do not change `index.html` or `README.md`. When you are done, I will take your art back to my cloud session, which puts it into the page, tests every scene and reviews it. So your output is files plus a manifest that describes them exactly.

## 0. Ground rules

- Work on the branch **`redesign-characters`**, which already exists on GitHub (made from `main`): `git fetch origin && git checkout -b redesign-characters origin/redesign-characters` (or `git checkout redesign-characters && git pull` if you already have it).
- Commit as me, with no co-author lines: `git config user.name homielabsus` and `git config user.email 75678644+homielabsus@users.noreply.github.com`. Don't add "Co-Authored-By" or any other trailer. Commit after each finished batch and push to `origin redesign-characters`. Do not merge to `main` and do not open a pull request.
- Put everything under a new top-level folder `art/` (layout in §6). Touch nothing else.
- **Original designs only.** No look-alikes of known characters: the clownfish and blue tang must not look like Nemo or Dory, the robots not like WALL-E, the dragon not like Toothless, the unicorns not like My Little Pony, the penguins not like Pingu, the astronaut not like Buzz Lightyear. No third-party models. The only outside assets allowed are CC0 (e.g. Poly Haven HDRIs, ambientCG textures). List any you use in `art/CREDITS.md`.
- This is for young children: friendly, cute, never scary (the Spooky Night ghosts, bats and pumpkins are cute too). Each character needs a clear silhouette, so it still reads when it is only 40-60 px tall on a phone.
- Use a current Blender (4.2 LTS or newer). Everything must be reproducible from a script (`blender -b <file>.blend -P art/tools/<script>.py`), so I can re-render after changes.

## 1. First find the code (read it, don't change it)

Read `index.html` to see each character's current shape, colours, proportions and how it moves. Search for these:

- **2D models.** They are created by `model(key, ar, draw, ax, ay)` (around line 5306). `draw` paints in a box 1 unit wide and `ar` units tall. `(ax, ay)` is the anchor point, in box fractions, that lands on the spot where the character is placed; the default is the centre (.5, .5). `put(c, M, size, x, y, {rot, sx, sy, a})` draws a model `size` px wide. The sprite is cached at the on-screen pixel size, which can be up to about 1500 px for big pieces in a 4K "Keep it" picture.
- **Scenes** are `defScene(...)` blocks (around lines 6100-6930). Each one positions and animates its models every frame as a function of time `t`.
- **3D worlds** are `def3D(...)` (around lines 7057-8100). Each has a camera, lights and one `step(t)` function that moves everything. The renderer is three.js **r128**.
- **Letter textures** are made by `makeTile()` (around line 1546). Each is a 96 px seamless tile, used as a CSS `background-image` clipped to the letters (`background-clip: text`), at `background-size` of about 0.46-1.1 em. So one tile repeat is roughly 20-60 px on screen.

## 2. The style: "soft 3D toy"

- Rounded, chunky, slightly squashed forms with generous bevels. They should feel like glossy vinyl toys or soft clay, not realistic. Big friendly eyes with a highlight dot, small simple mouths. No noses on most animals.
- Materials: the Principled BSDF only. Smooth satin plastic with roughness around 0.35-0.5, a soft sheen or rim. Avoid realistic fur, scales or noise: suggest them with shape and a few bold marks.
- Palette: bright, saturated and friendly, in harmony with the page's colours: ink `#1b1b3a`, sun yellow `#ffd23f`, pink `#ff7ac6`, purple `#8b5cf6`, paper `#fff7ec`. Keep each character's current main colours (clownfish orange and white, frog green, …) unless a change clearly helps.
- Light the same way everywhere: a soft key light from the top, slightly to the left; a soft fill; a gentle rim light from behind; soft ambient occlusion. Keep the light nearly frontal, because the page mirrors some 2D sprites to face the other way.
- **Outline:** a thin ink-coloured (`#1b1b3a`) outline, so characters pop off busy backgrounds. Use Freestyle or an inverted-hull Solidify. For 2D sprites, the outline should be about 2-2.5 % of the sprite's long side. In 3D, outlines are optional: use an inverted-hull mesh only if it stays cheap.
- Render with **Standard** colour management (or AgX "Punchy" if you check that the colours stay bright), Eevee or Cycles, with a transparent film. No baked ground shadows in 2D sprites.

**Stop after the style frame.** Before doing everything, make three pieces: the 2D clownfish (with its tail part), the 3D robot from Robot Disco 3D (with its dance clip), and the chocolate letter tile. Render them into `art/previews/style-frame.png`, with each piece shown on its scene's real background colours and at a small size (60 px) next to a large one. Commit and push, then **stop and ask me to approve the style** before going on.

## 3. Part A: 2D scene characters (about 80 models, 16 scenes)

Render each model as a **transparent WebP** (quality around 85, with alpha), orthographic camera, front or side view as the code draws it now.

- **Facing:** characters that move face **right** (+x), the same as now; the page mirrors them for left. Symmetric ones (butterfly, jelly, flowers…) face the viewer.
- **Size:** 512 px on the long side for pieces drawn up to about 0.3 of the stage; 1024 px for big ones (castle, sunflower, daisy, cosmos, tulip, leaf, giraffe, pirate ship, parrot, clapper board, popcorn, train engine and wagons, sun, haunted house, palms, volcano, brontosaurus). Leave 2-4 px of empty margin.
- **Parts that move separately** are rendered as separate images, each with its pivot. Keep today's split, so the existing animation code still works:
  - Fish: `FISH` body + `FISH_TAIL`. The tail pivots at its right edge, middle (anchor 1, .5) and sits behind the body.
  - Bird: `BIRD` + `BIRD_WING`. The wing pivots at its root (.15, .85) and flaps by squashing vertically.
  - Butterfly: `WING` + `BFLY_BODY`. One wing is drawn twice, mirrored, opening about the body.
  - The others: `PTERO`+`PTERO_WING`, `FAIRY`+`FAIRY_WING`, `PARROT`+`PARROT_WING`, `CLAP`+`CLAP_ARM`, the bee and its wings, and the train (`ENGINE`, `WAGON` ×3 colours, `WHEEL`). The wheel spins, so it must look right at any angle. Find each one's anchor in the code.
- **Colour variants** stay separate images: fish clown / tang / yellow / pink; coral pink / orange / purple; wagon yellow / green / purple; bird blue / red; ghost normal / "boo" face; …. Use the variant lists in the code.
- **The inventory by scene.** Check it against the code and include anything I missed:
  - Sunny Sky: sun rays + sun face, cloud, hot-air balloon, bird (+wing), tree.
  - Outer Space: moonlet, planet, UFO, rocket.
  - Under the Sea: fish ×4 (+tails), crab, jellyfish, coral ×3, starfish, shell.
  - Rainbow: heart, pink cloud.
  - Sunset: dark palm, boat, dusk cloud.
  - Snow Day: pine, cabin, snowman, penguin, snowflake.
  - Flower Garden: daisy, tulip, sunflower, cosmos, forget-me-not, leaf, petal, bee, butterfly.
  - Dino Land: volcano, brontosaurus, pterodactyl (+wing), triceratops, egg, palm, fern.
  - Candyland: candy cane, gumdrop, lollipop, wrapped sweet, donut, cupcake, ice cream.
  - Party Time: balloon, flag, gift.
  - Magic Castle: moon, castle, fairy (+wing).
  - Pirate Cove: ship, treasure chest, parrot (+wing), crab, gull.
  - Safari: acacia, giraffe, elephant, lion, monkey.
  - Spooky Night: moon, ghost (+boo), haunted house, pumpkin, cat, spooky tree, and a bat (the code has one that isn't used yet; make it anyway).
  - Movie Night: popcorn, clapper board (+arm).
  - Choo-Choo Train: engine, wagons ×3, wheel, tree.
  - Keep the snowflakes, petals and hearts simple: they are drawn many times at once.
- **Budget:** about ≤ 40 KB per small sprite and ≤ 120 KB per big one; ≤ 400 KB per scene; ≤ 4 MB for all of the 2D art.

## 4. Part B: 3D world characters (11 worlds)

Model and animate the characters and the main props. Skies, ground, star fields and grid roads stay in code.

- Space Ride 3D: rocket, flying saucer, planets ×3.
- Neon Sunset 3D: car, palm.
- Block World 3D: blocky animals, tree, flower, sailing boat. Keep this world **blocky** on purpose, toy-block style.
- Robot Disco 3D: robot (three colour variants), glitter ball.
- Dragon Sky 3D: dragon, castle on a floating island.
- Dino Valley 3D: T-rex, long-neck, triceratops, pterodactyl, hatching egg.
- Coral Reef 3D: clownfish, tang, puffer, turtle, whale, octopus, jellyfish, crab, submarine.
- Penguin Party 3D: penguin, polar bear, seal, snowman.
- Moon Buddies 3D: astronaut, green alien, rover, lander, Earth.
- Unicorn Land 3D: unicorn, winged unicorn, bunny.
- Bug Garden 3D: ladybird, bumblebee, caterpillar, butterfly, snail.

Technical rules (three.js r128 must load it):

- One **GLB per character**, saved as `art/3d/<world>/<name>.glb`. A character used several times (the clownfish school, the three robots) is one file; colour variants are separate materials inside it, named `var-<name>`.
- **Axes:** in Blender the character faces **−Y**, so Front view (Numpad 1) looks at its face. Z is up. The glTF exporter turns that into facing +Z, toward the page's camera. The origin goes at the feet centre for walkers, or at the body centre for swimmers and flyers. Apply all transforms. Scale: match the size of the current primitive model in its `def3D` world (for example a robot is about 3 scene units tall). Measure it in the code and give the height in the manifest.
- Up to about 8k triangles for small characters and 20k for hero ones; up to about 60k for a whole world. Apply modifiers (bevel, subdivision) before export.
- Materials: Principled BSDF only (base colour, roughness, metallic, emission). Prefer one shared 256×256 **palette texture** or vertex colours to many textures. No texture larger than 512 px. No procedural shader nodes that don't export.
- Export: glTF binary. Optional KHR_mesh_quantization (gltfpack's default is fine). **No Draco, no meshopt, no KTX2**, because the page has no decoders for them.
- **Animations:** looping clips that animate **in place** (no root motion: the page moves characters along their paths in code). Use 24 or 30 fps, with seamless loops of 1-3 s. Name the clips `idle`, `walk`, `swim`, `flap`, `dance`, `spin`, `wave` and so on, after what each character does today in its `step(t)`. Rigging: simple bones or object hierarchies, no shape keys unless they are cheap.
- **Budget:** ≤ 400 KB per GLB and ≤ 1.5 MB per world.
- **Poster:** for each world, render a 1280×720 WebP poster of it (≤ 150 KB), `art/3d/<world>/poster.webp`. The page shows it while three.js is still loading.
- Check every GLB in a tiny local test page with **three@0.128.0** and its `examples/js/loaders/GLTFLoader.js` (from cdn.jsdelivr.net/npm/three@0.128.0). It must load with no console warnings and the clips must play. Keep that test page in `art/tools/viewer.html`.

## 5. Part C: letter materials (textures for the word)

The word stays live text: any language, emoji, up to 200 characters. **Do not make letter models.** Make the materials the letters wear:

- **Seamless tiles**, 256×256 transparent-or-opaque WebP, ≤ 25 KB each, one per textured look: tiger, dino scales, chocolate bar, lava cracks, slime goo with bubbles, diamond facets with sparkles, glitter, galaxy stars, sprinkles, melon seeds. They are seen at about 20-60 px per repeat inside letters, so make them bold, simple and readable at that size: few elements, clear shapes, soft toy shading (bake from a lit 3D surface, e.g. real 3D sprinkles or bubbles on a plane, rendered from the top).
- **Material ramps**, 512×128 WebP, a vertical gradient strip stretched over the letter height, for the shiny looks: chrome, gold, diamond, ice, bubble gum gloss, movie-star gold. Render them from a real material, e.g. a bevelled bar lit by an HDRI.
- Every tile must tile perfectly. Prove it with a 3×3 contact sheet per tile in `art/previews/looks/`.

## 6. What to deliver

```
art/
  README.md         style notes, how to re-render, Blender version used
  CREDITS.md        any CC0 assets used (or "none")
  manifest.json     everything below, described exactly
  blender/          the .blend sources (File > Compress; each ≤ 25 MB, otherwise leave it out and tell me)
  tools/            render_2d.py, export_3d.py, render_looks.py, check.py, viewer.html
  2d/<scene>/<model>[-<variant>][-<part>].webp
  3d/<world>/<name>.glb, poster.webp
  looks/<look>-tile.webp, <look>-ramp.webp
  previews/         style-frame.png, a contact sheet per scene and per world, looks/
```

`manifest.json` (one entry per file):

```json
{
  "version": 1,
  "blender": "4.x.x",
  "2d": [{ "model": "FISH", "variant": "clown", "scene": "sea", "file": "2d/sea/fish-clown.webp",
           "w": 512, "h": 300, "ar": 0.586, "anchor": [0.5, 0.5], "faces": "right",
           "parts": [{ "model": "FISH_TAIL", "file": "2d/sea/fish-clown-tail.webp", "w": 180, "h": 200,
                        "anchor": [1, 0.5], "at": [-0.4, -0.01], "behind": true }] }],
  "3d": [{ "world": "robot", "name": "robot", "file": "3d/robot/robot.glb", "height": 3.0, "origin": "feet",
           "faces": "+z", "tris": 12000, "variants": ["var-pink", "var-teal", "var-gold"],
           "clips": [{ "name": "dance", "seconds": 2.0, "loop": true }], "bytes": 210000 }],
  "posters": [{ "world": "robot", "file": "3d/robot/poster.webp" }],
  "looks": [{ "look": "choco", "tile": "looks/choco-tile.webp", "ramp": null }]
}
```

`model` uses the code's names (FISH, FISH_TAIL, WAGON…). `at` is the part's position relative to the body in units of the body's width, as in the code. `check.py` must validate the manifest (every file exists, sizes and budgets hold, every model in the code is covered or marked `"skipped": "<reason>"`) and print a budget table.

## 7. Order of work

1. Read the code (§1) and write `art/README.md` with your inventory.
2. Make the style frame (§2). **Stop and ask me.**
3. After I approve: the 2D scenes one by one, then the 3D worlds, then the letter materials. Commit and push after each scene or world, with a contact sheet.
4. Run `check.py`, commit, push to `redesign-characters`. Then tell me: the final commit, the budget table, anything skipped or changed from this brief and why, and a one-line description of each world's clips.

Then I'll take it to my cloud session, which builds it into the page.
