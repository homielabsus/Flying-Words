# Flying Words design system: Toy Box (locked)

This is the design reference for the whole game. It was approved on 2026-12-14, from the Under the Sea design test (`../design-test-sea.html`, commit `dfa840d`, review package `flying-words-design-test-review.zip`).

- **Ground truth:** the test screen as shown in `previews/design-test/`, plus the approved style frame `previews/style-frame.png`. Every later screen, sprite, icon and background must match them.
- **Changing a value:** only with the owner's approval, recorded here.
- **How sprites are made:** `README.md` (this folder) explains the Blender pipeline. This note says what the result must look like.

**Ground rule for all redesign work: design only.** Do not change:
- elements, text or interactions;
- timing, sounds or speech;
- saving or export, or settings;
- accessibility names.

Every batch step lists the files it changed and confirms that no functional code path was altered, measured the way the design test was (`previews/design-test/`, and the review package's `04_no_functional_change.md`).

---

## 1. Palette

### UI tokens (unchanged, from `index.html` `:root`)

| Token | Hex | Role |
|---|---|---|
| `--ink` | `#1b1b3a` | Every outline (UI and art), offset shadows, text, the selected tab |
| `--paper` | `#fff7ec` | Page background, with faint pink and blue dots |
| `--sun` | `#ffd23f` | GO!, the badge, done stars, "on" state of Auto Play |
| `--accent` | `#ff7ac6` | Accent pink |
| (no token) | `#ffffff` | Buttons, tiles, tabs, pills |
| (no token) | `#ff4fa3` | NEW tags, count bubbles |
| (no token) | `#b6f36b` | "On" state (Shuffle, Sound, Calm) |
| (no token) | `#6f6d90` | Secondary text |

### Art palette (icons, mascot, props)

The same family as the UI tokens, so art and UI read as one set:

- Sun `#ffd23f`
- Pink `#ff7ac6`
- Purple `#8b5cf6`
- Sky `#2fb8ff`
- Leaf `#3ddc4c`
- Red `#ff5a6e`
- Orange `#ff8a3c`
- White `#fbfaff`
- Lilac `#d9d3f2`
- Grey `#b9b6d6`
- Ink `#1b1b3a`

Characters keep the main colours of today's code drawings, as in the approved art set.

### Scene backdrops

Each scene's backdrop is a calmer, less saturated version of its old code gradient:
- **Saturation:** about half of the old one. The backdrop's HSL saturation must stay at or under half of the word's (95%). Under the Sea measured 45%.
- **Under the Sea, as approved:** water `#a9dde2` → `#66a9c4` (at 45%) → `#356f92`, with a pale surface glow at 35% strength.

### Word colour rule

- **Where the hue comes from:** the word's hue comes from its scene's palette, not from any random hue. The same random number that used to pick the hue now picks one entry of the scene's list (`sceneHue()` in the test page), so nothing else in a run shifts.
- **Lightness:** the looks keep their own lightness, `hsl(h 95% 55–58%)`.
- **Scenes without a palette** (Mix, photos) keep the random hue.
- **Fixed-colour looks:** looks with their own fixed colours (Rainbow, Chrome, Neon and so on) keep them.

### LOCKED CONDITION 1: word-hue value contrast, every scene

**Every hue in a scene's word palette must pass a value-separation check against that scene's backdrop.** This applies to all scenes, 2D and 3D, before the scene ships.

**The check:**
1. **Word value:** the CIE L\* of the word's base colour `hsl(h, 95%, 56%)`.
2. **Backdrop value:** the median L\* of the scene backdrop in the **word zone**. The zone is the middle 70% of the stage's width, from 20% to 70% of its height. It is measured at 1280×800 (stage 833×704) and on a phone (stage 686×1076). The backdrop means the backplate as drawn (cover, bottom-aligned) plus any light rays, without creatures. A 3D world is measured on its stage as the game draws it, models on and word hidden, at a fixed moment of its film (`tools/stage3d.js` photographs it into `previews/stage3d/`).
3. **Pass:** |word L\* − backdrop L\*| ≥ **20** at both sizes. A hue must also not be the backdrop's own hue family (for example no blue word on blue water), so the word separates by hue as well as by value.
4. **Result:** each scene's palette and its measured numbers are written into the table below. A failing hue is removed from the palette, or the backdrop's word-zone value is moved. The backdrop stays calm (section 4).

**Measured on the approved Under the Sea test.** The word zone's median L\* is 68.6 at both sizes; the 10th to 90th percentile spans 59 to 79.

| Hue | Name | Word L\* | Gap | Result |
|---|---|---|---|---|
| 8 | coral | 56.2 | −12.4 | **fails** |
| 26 | tangerine | 66.5 | −2.1 | **fails** |
| 46 | sun | 82.6 | +14.0 | **fails** |
| 334 | pink | 55.1 | −13.5 | **fails** |

- **Lightening coral and pink can't fix this backdrop.** Even at 85% lightness they reach only L\* 82.4 and 81.0, a gap of about 13.
- **What does pass:** hues 54–92 (lemon to lime, L\* 89–95) are light enough. Hues 222–278 (blue to violet) are dark enough, but they share the water's hue family.
- **So Under the Sea needs either:**
  - **(a) A restricted palette:** light hues only, for example lemon 56 (+23.0), lime 80 (+22.0) and green 90 (+20.3).
  - **(b) A deeper water band behind the word:** a word-zone median of about L\* 46 lets sun (+37) and tangerine (+21) pass. It changes the approved backdrop.
- **The owner chose (a)** on 2026-12-14: Under the Sea's word palette is lemon 56, lime 80 and green 90. The approved backdrop stays as it is.

**How to run the check:** `blender -b --factory-startup -P art/tools/design_check.py`.
- It reads `SCENE_HUES` from `index.html` and each scene's `art/2d/<scene>/backplate.webp`.
- It measures both sizes and also prints the download budget (condition 3).
- It exits 1 on any failure.

| Scene | Word palette (hues) | Backdrop word-zone L\* | Gaps | Status |
|---|---|---|---|---|
| Under the Sea | 56, 80, 90 | 68.6 (both sizes) | +23.0, +22.0, +20.3 | passes |
| Under the Sea (approved test, replaced) | 8, 26, 46, 334 | 68.6 | −12.4, −2.1, +14.0, −13.5 | failed |
| Sunny Sky | 350, 325, 280, 15 | 84.5 | −30.5, −28.4, −35.5, −25.0 | passes |
| Rainbow | 345, 325, 215, 300 | 91.8 | −37.6, −35.7, −37.9, −31.6 | passes |
| Candyland | 265, 235, 0, 220 | 87.3 | −45.3, −49.7, −33.7, −38.1 | passes |
| Flower Garden | 330, 275, 0, 300 | 87.0 | −31.4, −40.4, −33.4, −26.8 | passes |
| Dino Land | 230, 270, 320 | 86.7 | −45.7, −42.5, −29.9 | passes |
| Safari | 235, 280, 340 | 82.8 | −45.1, −33.7, −28.1 | passes |
| Snow Day | 345, 320, 280, 10 | 85.6 | −31.3, −28.8, −36.5, −28.6 | passes |
| Choo-Choo Train | 355, 325, 265, 10 | 85.7 | −32.0, −29.6, −43.7, −28.7 | passes |
| Outer Space | 55, 90, 165, 35, 325 | 15.3 | +75.4, +73.6, +72.9, +58.0, +40.8 | passes |
| Spooky Night | 35, 85, 150, 55 | 21.7 | +51.6, +68.0, +65.4, +69.0 | passes |
| Sunset | 55, 65, 80 | 42.1 | +48.6, +51.8, +48.5 | passes |
| Party Time | 55, 85, 165, 45 | 36.9 | +53.8, +52.8, +51.2, +44.8 | passes |
| Pirate Cove | 350, 325, 285, 10 | 88.1 | −34.2, −32.0, −36.4, −31.1 | passes |
| Magic Castle | 50, 65, 85, 165 | 26.0 | +60.2, +68.0, +63.7, +62.2 | passes |
| Movie Night | 55, 90, 170, 25 | 18.0 | +72.7, +70.9, +70.5, +47.7 | passes |
| Space Ride 3D | 55, 90, 165, 35, 325 | 15.5 / 15.7 | +75.2, +73.4, +72.7, +57.9, +40.7 | passes |
| Neon Sunset 3D | 55, 90, 170, 25 | 28.0 / 22.3 | +62.7, +60.9, +60.5, +37.7 | passes |
| Block World 3D | 235, 255, 265 | 69.4 / 84.2 | −31.8, −31.0, −27.4 | passes |
| Robot Disco 3D | 55, 90, 165, 25 | 38.1 / 34.3 | +52.6, +50.8, +50.0, +27.7 | passes |
| Dragon Sky 3D | 230, 250, 270 | 81.5 / 74.3 | −40.5, −44.6, −37.3 | passes |
| Dino Valley 3D | 235, 270, 330 | 78.2 / 79.1 | −40.5, −34.0, −22.6 | passes |
| Coral Reef 3D | 60, 85, 130 | 55.5 / 58.2 | +39.8, +34.2, +30.9 | passes |
| Penguin Party 3D | 250, 260, 270 | 81.0 / 71.8 | −44.0, −40.9, −36.8 | passes |
| Moon Buddies 3D | 55, 90, 165, 30 | 36.5 / 23.5 | +54.2, +52.4, +51.6, +32.9 | passes |
| Unicorn Land 3D | 330, 300, 265, 225, 10 | 88.4 / 87.3 | −32.9, −28.2, −46.4, −43.5, −31.4 | passes |
| Bug Garden 3D | 330, 275, 0, 300 | 83.0 / 86.1 | −27.4, −36.4, −29.4, −22.8 | passes |

The 2D figures are the same at both sizes (within 0.1). A 3D world sees more sky and floor on a phone, so its two figures (1280×800 / phone) differ; the gaps shown are at 1280×800, and both sizes pass. **The rule for the rest:** day scenes get a pale backdrop (word zone L\* 83–92) and dark word hues (red, pink, purple, blue away from the sky's hue). Night scenes get a dark one (L\* 15–42) and light word hues (lemon, lime, mint, gold). A large pale prop that sits behind the word at night (the Magic Castle) is tinted by the night (`dusk()` in `index.html`) so light words stay clear in front of it.

---

## 2. Character template (2D sprites and 3D models)

These are the approved style frame's rules, as built by `tools/fw.py` and `tools/render_2d.py`:

- **Form:** each part of the old code drawing keeps its outline and is puffed up like a balloon. Forms are rounded, chunky and slightly squashed, like glossy vinyl toys. Silhouette, proportions, box (`ar`) and anchor stay exactly as in the code model, so a sprite replaces a drawing where it stands.
- **Material:** Principled BSDF only. Satin vinyl, roughness 0.35–0.5, a light clear coat. No fur, scales, noise or textures on characters.
- **Gloss:** a soft white highlight on the upper left of each main form, from the key light. Painted gloss decals on icons sit at 40–55% white, upper left.
- **Light (identical in every render):** a soft key from the top, slightly left; a warm fill from the right; two gentle rims from behind; a pale ambient world for soft occlusion. Nearly frontal, because the page mirrors sprites.
- **Outline (2D only):**
  - outside: ink `#1b1b3a` at **2.25% of the sprite's long side**, even all round;
  - inside, where parts overlap: **0.9%** lines;
  - a part sprite (tail, wing) gets the same outline width in screen pixels as its body.
- **3D:** the same materials, no outlines. Plain material colours exported as their hex values, so a GLB shows the same colour as the page's code colours. Emission only for lights, screens and eyes.
- **Faces:**
  - eyes are real spheres (ink iris, white catch-light);
  - cheeks are soft pink blush ellipses;
  - mouths are small and simple.
  - No look-alikes of known characters.
- **Joints:** a swinging part grows out of a rounded stalk on the body. Its root hides under the body, and the outline stays open over the root, so the two read as one piece at every angle.
- **Files:**
  - 2D sprites: WebP, 512 px master on the long side, quality 85, straight alpha, no ground shadow, Standard view transform;
  - 3D: GLB.

## 3. Icons (replacing every device emoji in the UI)

- **Same pipeline and look as the characters.** Inflated toy shapes, the same light and material, the ink outline at 2.25% of the long side, and a gloss decal upper left. Colours come from the art palette (section 1).
- **Size:** 128×128 px WebP, with the shape centred and a small margin, so an icon fills its box about as much as an emoji glyph.
- **One idea per icon:** a bold silhouette that reads at 16 px and in greyscale. Use 1–3 colours plus ink, no text and no fine detail.
- **How icons go on the page (design only):**
  - **The emoji stays in the page:** the same element, the same text, the same box size.
  - **Where an emoji has its own element** (tiles, tabs, buttons, stars): that element is made invisible (`visibility: hidden`) and the icon is painted over exactly its box (`::before`, `inset: 0`, `contain`).
  - **Where the emoji sits inside text** (badge, hint): it is wrapped in `span.bpi[data-e]` > `span.eg`. The glyph is clipped away (`clip-path: inset(50%)`), so it keeps its space and stays readable by screen readers.
  - **States:** an alternate icon follows the state the control already reports (`aria-pressed`), never new logic.
- **The test set:**
  - 33 icons in `ui/icons/` (see `previews/design-test/` and the review package's contact sheet);
  - the dice for Mix and surprise;
  - 14 move tiles;
  - 5 tabs;
  - the camera and star;
  - play/pause, shuffle/in-order, stopwatch, speaker off/on and turtle;
  - sparkle and pointing hand;
  - brick for Chunky 3D.

### LOCKED CONDITION 2: complete the own-icon set

**No device emoji anywhere in the UI by the end of batch work.** That covers:
- the remaining 29 move tiles;
- the style marks (25 more, besides Chunky 3D), used on the style tiles and in the badge;
- the Party badge 🎆;
- the scene emoji wherever the UI shows them (for example the keep panel);
- any other UI emoji found in the batch audit.

**Exempt:** the Emoji tab's picker, because that is content the child types, as are emoji inside the child's own word.
Also exempt: the emoji stickers (the child picks them), the picker's group buttons, and the demo words the game types by itself.

**Status after batch step 2: done.** 118 icons in `ui/icons/`:
- **How:** a small script at the end of `index.html` wraps each emoji in the UI's text in `span.bpi[data-e]` > `span.eg` as the text appears or changes.
  - The glyph is clipped away but keeps its box and stays text, and `tools/icon_rules.py` writes the CSS that paints its icon.
  - It covers move tiles, the badge, the keep panel's summary, dialogs, booth and camera buttons, toasts and picker messages.
- **Emoji drawn by CSS** (the 📌 pin, the photo-drop overlay, the cut-out badges): the icon is the `content`, with the emoji as its text alternative, in the emoji's measured box.
- **The star:** it turns into the trophy at 70/70, as its text does.

**Kept as device emoji by the owner's decision (2026-12-21):** plain-text fields that can only show characters, not images.
- the text box's placeholder (🦖🦖🦖 among its rotating hints, and "Type ANYTHING! 😄");
- the browser tab's title ("✨ " + the word).

Replacing those would mean changing text, so they stay.

## 4. Backgrounds: calmness and layering

- **The word leads.** The backdrop must be calmer and less saturated than the word: at most half its saturation, and value-separated from it (condition 1).
- **Layers, back to front:**
  1. **Backplate.** One rendered WebP per scene, 1600×1000, quality 80, drawn to cover the stage, bottom-aligned. It holds the sky or water gradient and the distant set pieces.
     - Distant pieces are toy-shaped, with no ink outline, and hazed toward the backdrop colour (far 55%, mid 30%).
     - They stay in the **bottom 30% of the stage**. The word zone holds only the gradient and soft light.
  2. **Light.** Rays and glows stay soft. Under the Sea's rays fade from white at 13% to nothing.
  3. **Ground.** The code's ground shape, filled with a seamless 256 px texture tile at `u × 0.4` (u is the smaller side of the stage). It gets a soft light on top (white 18%), a soft shade below (brown 16%) and a thin ink edge (`rgba(27,27,58,.35)`, `u × 0.004`).
  4. **Props and creatures.** Toy sprites with the full ink outline, at the code's sizes and anchors. Code-drawn soft shapes that remain (seaweed, tentacles) get a thin ink outline (alpha 0.5–0.55) and calmer colours.
- **Static parts** (backplate, ground, props) are painted once per size into a still layer. An unchanged layer is never redrawn.

## 5. Logo and mascot

- **The mascot is an original round bird.** It has a sun-yellow ball body, purple scalloped wings spread sideways, a purple teardrop tuft, an orange beak and feet, sphere eyes and pink blush. The master is `test/mascot.webp`, 512 px.
- **It is only the logo mark.** It appears beside the name in the title area, which exists at widths of 900 px and up. It never appears on the stage, never in front of the word, never as a new element or control, and never with an interaction. On phones there is no title area, so there is no mark.
- **Logo lock-up:**
  - **Mark:** 54 px box (about 46 px visible). It keeps the title row's height: margins −12 / −2 / −12 / −6 px.
  - **Gap:** 4 px between mark and name.
  - **Name:** "Flying Words" in Fredoka 700 at 30 px, fill `#ffc83d`, 7 px ink stroke painted under the fill, and a solid ink drop of 0 3 px.
- **Smallest size:** 40 px for the mark. It must read at 40 px and in greyscale (checked in `previews/design-test/05_logo_mark_check.png`).

## 6. UI styling (kept as is; icons and logo are the only changes)

- **Font:** Fredoka 700, weights 800 and 900 for labels and counters.
  - word: scaled to fit;
  - input and GO!: 26 px (22 px on a phone);
  - hint: 17 px;
  - pills: 16 px;
  - tabs: 15 px;
  - tile labels: 12.5 px.
- **Borders:** solid ink, 3 px (tabs, tiles, pills, badge, stars), 4 px (input, dice, GO!), 2 px (tags).
- **Shadows, the signature:** solid, unblurred ink offsets.
  - `0 3px 0`: tabs and pills;
  - `0 4px 0`: tiles;
  - `0 6px 0`: GO! and dice;
  - `4px 4px 0`: badge and stars.
  - A pressed control moves down 3–5 px, and its shadow shrinks to match.
- **Shapes:** pills 999 px, tiles 18 px, tabs 14 px, round buttons 50%. The badge tilts −5°.
- **States:** "on" is sun or `#b6f36b`, selected is an ink fill with white text, NEW tags are `#ff4fa3`, and focus is a visible 4 px outline.

These values are the system as it ships. Batch work does not restyle the UI beyond icons and the logo.

## 7. Composition

- **The word is the hero:** centred on the stage and sized by the page's own fitting. **Nothing is drawn in front of the word.**
  - The scene canvas sits below the word.
  - Confetti and the ring effect pass behind the word (stacking order only; when they fire is unchanged).
  - Badge, stars and buttons keep their corners.
- **Stage furniture:**
  - badge: top left;
  - stars: top right;
  - hint: bottom left;
  - camera: bottom right.
  - Art must not put important detail under them.
- **Scene bands:**
  - The ground and its props sit in the bottom band (the ground line at 90% of the height, props up to about 30% of the smaller side tall).
  - Swimmers and fliers cross the middle and may pass behind the word.
  - The word zone (section 1) stays visually quiet.
- **Sizes** are relative to `u`, the smaller side of the stage, exactly as in the code models. Under the Sea: fish 0.10–0.16 u, crab and jelly 0.12 u, corals 0.22–0.30 u.
- **Motion:** all timing, easing and motion formulas are unchanged (design only). Art swaps the drawing, never the movement.

## 8. Loading and download budget

### LOCKED CONDITION 3: per-scene lazy loading and a tracked budget

- **Art loads per scene,** the first time that scene is shown, as the test does: a picture is requested the first time it is drawn, and until it arrives the old drawing stands in. UI icons and the logo load with the page.
- **Track totals against the projection** at every batch step. Record the new figure here and flag it if a step would push past the budget.

| Budget | Projection | Now (step 5: all 16 2D scenes, all 11 3D worlds, 118 icons, 27 scene tiles and the letter looks wired in) |
|---|---|---|
| All scenes, everything | about 7.1 MB (2D 2.11, 3D 4.06, posters 0.29, letter tiles 0.10, about 108 icons about 0.28, backplates and textures about 0.24, logo 0.02) | 6.64 MB wired in (step 5 added the letter looks, 0.10 MB, each loaded the first time its look is on the stage); 6.64 MB of art made (2d, 3d, looks, ui) |
| First screen (page, UI icons and logo, one 2D scene) | about 1.3 MB (with the full icon set of about 0.28 MB) | 1.42 MB at most, with the heaviest 2D scene (page 0.82; step 5 added 3.6 KB of page code and no first-screen download, `art/ui` 0.33, Flower Garden 0.27). Measured in a browser, a first visit loads the page and 61 KB of icons, then the scene's art the first time it is shown (Garden 273 KB, Under the Sea 202 KB): about 1.1 MB. The 27 scene tiles (160 KB) load with the Scenes tab. A 3D world's models load the first time the world is shown (Coral Reef 921 KB is the heaviest, Neon Sunset 106 KB the lightest), after three.js itself. |
| One icon | about 2.6 KB | 2.8 KB on average (118 icons, 325 KB, plus the 17 KB mascot) |
| One backplate and texture | about 15 KB | 5–15 KB a backplate, about 1 KB a ground tile |

**Opened from disk** (`file://`), a browser won't save a canvas holding image files. Nor will it fetch a file from disk. So there each scene's pictures come from `art/2d/<scene>/pictures.js` and each 3D world's models from `art/3d/<world>/models.js` (the same files as data, made by `tools/disk_packs.py`). A served page never requests these files, so they are not in the budget. `design_check.py` fails if one is out of date.

## Change log

- 2026-12-14: locked from the approved Under the Sea design test, with conditions 1–3. Condition 1 measured on Under the Sea: the test palette fails, and option (a) or (b) awaits the owner's choice.
- 2026-12-14, batch step 1: option (a) chosen (Under the Sea hues 56, 80, 90).
  - **Into the game:** the approved test went into `index.html` (`build_design_test.py --apply`).
  - **Art moved:** icons and mascot to `art/ui/`, the sea backplate and sand to `art/2d/sea/`.
  - **New check:** `tools/design_check.py` was added and passes.
- 2026-12-14, batch step 2: the own-icon set completed (condition 2).
  - **New icons:** 85 more, made by `tools/scenes2d/ui_icons.py`.
  - **Wiring:** the emoji wrapper and `tools/icon_rules.py` CSS put them in place.
  - **Left as device emoji:** the placeholder and tab title stay, awaiting the owner.
- 2026-12-21: the owner keeps the emoji in the placeholder and tab title (plain-text fields), so condition 2 is complete.
- 2026-12-21, batch step 3: the other 15 2D scenes.
  - **Sprites:** `put()` swaps in each model's picture by its key (`TOY_DIR`), so no scene's motion changed.
  - **Backdrops:** a calm backplate and a ground tile per scene (`tools/backplates.py`), and calmer code-drawn colours with thin ink edges.
  - **Word hues:** each scene's palette passes condition 1 (table above).
  - **Scene tiles:** pictures of each scene, loaded with the Scenes tab. While the tiles are drawn, no scene art is requested.
  - **Loading and saving:** art loads per scene on first show (condition 3). Pictures and GIFs save from a served page and from disk (the step 1 sea pictures had stopped saving from disk; fixed here).
  - **Smaller files:** Garden's flowers are now 512 px, half their old size and enough for a 4K save.
  - **Icons' .blend files:** split in three, each under 25 MB.
- 2026-12-21, batch step 4: the 11 3D worlds.
  - **Models:** each world puts on its GLB characters (`GLB` in `index.html`). A model part is matched to the page shape of the same place, size and colour, then hung on that shape, which is hidden. So the code's motion carries the model, and every shape moves exactly as before (checked frame by frame in all 11 worlds). A model part takes its twin's colour each frame, so flashing LEDs, glows and fades still play.
  - **Loading:** a world's models load the first time it is shown, never for a Scenes-tab tile; until they arrive, the page's own shapes stand in.
  - **Backdrops:** Coral Reef's water and Dragon Sky's sunset are calmer (saturation at most half the word's in the word zone); the other nine already were.
  - **Word hues:** each world's palette passes condition 1, measured on its stage (`tools/stage3d.js`).
  - **Scene tiles:** pictures of the 11 worlds, as for the 2D scenes.
  - **Saving:** pictures and GIFs save from a served page and from disk (`models.js` packs).
- 2026-12-28, batch step 5: the letter looks.
  - **Art:** the rendered tiles and ramps in `looks/` take the place of the page's own (`makeTile()` tiles and CSS gradients) in the 14 looks that have them: tiger, dino, chocolate, lava, slime, diamond, glitter, galaxy, sprinkles, melon (tiles, at the same `background-size` as before, so one tile is one repeat), chrome and its gold, movie star, ice (ramps, stretched over the letter as the gradients were).
  - **Diamond:** its tile is opaque, so its ramp lies over the gems as a soft-light sheen.
  - **Bubble gum:** the ramp is pink, so it is shown in each letter's own hue (`background-blend-mode: color`), keeping the word-colour rule.
  - **Loading:** a look's files load the first time the look is on the stage (`lookArt()` in `index.html`), never for the Styles tab's tiles; until they arrive, or if they can't, the look stays as it was.
  - **Saving:** the same tiles and ramps are drawn in kept pictures, GIFs and videos. From disk they come as data (`looks/pictures.js`, made by `tools/disk_packs.py`; `design_check.py` checks it is up to date).
  - **Before and after:** `previews/looks/step5/`.
- 2026-12-28, batch step 6: the final pass. Nothing needed changing; measured:
  - **Condition 2:** no device emoji shows anywhere in the UI, other than the two kept (the placeholder and the tab title). Checked in 10 states (start, the five tabs, a toast, the keep panel, the photo picker, the camera booth), at 1280×800 and on a phone. The same scan finds 16–60 device emoji per state on the page before the redesign, so the scan works.
  - **Condition 1:** `design_check.py` passes, every scene and world at both sizes (run on Blender 5.3.1 as a Python module, `pip install bpy`).
  - **Condition 3:** 6.64 MB of art (budget about 7.1 MB); the first screen is still 1.42 MB.
  - **Accessible names:** the accessibility tree is identical to the page before the redesign (`main`) in those 10 states at both sizes.
  - **Composition:** at the centre of every letter, in every scene at both sizes, the word is on top (672 letters); the mascot is only the logo mark.
