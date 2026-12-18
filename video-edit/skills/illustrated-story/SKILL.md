---
name: illustrated-story
description: Illustrated-story graphics over a talking-head reel - ONE hand-drawn world (flat gouache-style drawings, one locked palette) whose characters and objects move between the drawing and the live shot - a full-frame drawn scene that a leaf (or any) cluster wipes in and out on a word, a camera push into the drawing, signs that pop and swap on key words, a character that flies out of the drawing over the speaker, a drawn object held on the palm or floating by the head that follows the person and changes state (whole -> cut -> bitten), a rain of objects that frames the face, and drawn people (a family, a crowd) standing on the real room's floor around the speaker, gently alive, even hugging them. Made with HyperFrames + Apple Vision tracking. Use when the user wants "ilustrovana priča", "crtana grafika kao u onom videu", "nacrtani svet oko mene", "da mi limun stoji na dlanu", "kao Hannah Fry snimak", "lišće prelazi preko kadra", "ilustracije koje izlaze iz crteža", "porodica oko mene", "nacrtani ljudi stoje u sobi", "da me zagrle", or shows a reel with such illustrated explainer graphics and wants that look.
---

# Illustrated story

> **Style:** Istok house style by default (`../basic/STYLE.md`). If
> `~/.config/video-edit/style.md` exists, read it first - the person's own
> rules win.

The look: the video tells its story through **one drawn world**. A thing the
speaker names becomes a drawing; the drawing replaces the shot for a few
seconds, and its characters cross back into the live picture. What makes it
read as designed instead of "stickers on a video":

1. **One world, one palette, one hand.** Every drawing comes from the same
   subject (figs and wasps, lemons and a city, coffee and a café...) and the
   same 6-8 colours. Flat shapes, no outlines, a little paper grain. Never mix
   clip-art styles.
2. **Every graphic lands on a word.** Pops, swaps, wipes, entrances: on the
   first syllable of the word that names them (word times from words.json).
3. **Things cross the border.** At least one character leaves the drawing
   and moves over the live shot (a bee, a wasp, a leaf), and at least one
   object lives with the speaker (on the palm, beside the head) - that is
   what ties the two worlds together.
4. **Objects change state with the story.** Whole -> cut open -> bitten, a
   closed sign -> an open one. A swap, never a second unrelated object.
5. **The cut is carried by the drawing.** Into and out of a drawn scene a
   cluster (leaves, branches with fruit) sweeps across and covers the join;
   no plain crossfades.
6. **The face stays free.** Rain and props keep out of the face; drawn
   scenes are short (3-6 s) so the person carries the video.
7. **Captions** stay the house captions (subtitle skill); over a drawn scene
   they still sit in the free slot.

## Files

- `scripts/track_anchors.py video.mp4 track.json [--every 2] [--joins joins.txt]`
  - face box and palm points per frame (Apple Vision, compiled once from
  `anchors.swift`), smoothed inside each clip. Pass the cut list's joins so an
  anchor jumps with a zoom change instead of sliding.
- `scripts/watercolor.py` - the watercolour painter for assets (see "Watercolour look").
- `scripts/make_story.py story.json` - writes the HyperFrames project
  (`index.html` + `compositions/story.html`) next to story.json. **The full
  story.json schema is the script's docstring** - read it.
- `sample/` - a complete story.json and its drawings (lemons, a night city
  with a cat, CITTÀ / CURIOSITÀ signs, a bee, a leaf-and-lemon wipe): copy it
  to start, change the world.

## Workflow

Works on a video that is already cut (and usually zoomed) - the **basic** /
**zoom** / **plan-editor** render, plus its `words.json`.

1. **Story beats.** Read the transcript and pick 3-6 moments: what becomes
   a drawn scene (one, at most two per minute), which object the speaker
   "holds", what flies, what rains at the hook. Write them as a short table
   (time, word, what happens) and show it to the person **before drawing** -
   they decide the world and the beats.
2. **The world and palette.** One subject and 6-8 colours, written down
   (hex) and used for every asset. Pick from the video's topic, never generic.
3. **Assets.** Draw SVGs in code (flat shapes, the locked palette, an
   `feTurbulence` grain filter, no strokes) into `<proj>/assets/`:
   scene layers back -> front (sky / mid / front for parallax), the signs or
   labels (text in the video's language, a small translation under it is
   fine), each state of each prop, the flyer, the wipe cluster (900 px wide,
   full height, dense enough to hide the edge). Check each one as PNG
   (`rsvg-convert` or a snapshot) before using it.
4. **Footage.** Copy the cut video into `assets/bg.mp4` as an intermediate
   (VideoToolbox `-q:v 85`, `-g 25` so seeking is exact).
5. **Track** (only when props sit on the face / palm):
   `track_anchors.py assets/bg.mp4 track.json --joins joins.txt`. It reports how
   many frames had a face and a hand. Hands hidden (behind a laptop, out of
   frame) -> use `face` or `chest`, or ask the person to film the line with
   the palm up.
6. **story.json** from the beats (times = word starts), then
   `make_story.py story.json`.
7. `npx hyperframes check --json` - fix errors. Then look:
   `npx hyperframes snapshot --at <t1>,<t2>,... --json` on every beat, and
   strips of the wipes (`ffmpeg ... fps=10,tile=8x1`) - the join must never
   show a hard vertical edge, the face must stay free, props must sit where
   the hand / head is.
8. `npx hyperframes render --gpu -o <name>_story.mp4`. This keeps the
   video's own sound.
9. Then the rest of the edit as usual: captions (subtitle / plan-editor
   render), music (**music** - the drawn scene is a natural `promena`),
   mix, `check_video.py`, send.

## No sound effects on graphics, and don't overload (user, 2026-11-30 / 12-01)

- **No generic sound effects on graphics**: no whooshes, pops, drips, swishes
  on entrances, wipes or swaps ("neću te zvukove u grafikama"). The only
  exception is a real sound that belongs to the drawn thing itself - the
  mailman's bicycle bell stayed ("to je dobra fora"). Ask if unsure.
- **Don't overload.** No graphics around B-roll or around a phone / screen
  insert ("da ne bude previše"). One graphic idea per lesson section is
  plenty; when the person says a further graphic would be too much, stop.
- Graphics never contradict the message (a lesson about performance /
  being natural gets no drawn gags).

## Prefer the room over a cutaway (user, 2026-11-30)

A full-frame drawn scene reads as B-roll. The stronger level: the drawing
lives **in the speaker's own shot while they talk** - a `rooms` block. The
speaker is cut out (`npx hyperframes remove-background clip.mp4 -o cut.webm
--quality best`, on the exact span), the drawing sits BEHIND them on the
real room (a tree growing from the table, little hills along the table's
back edge, a rider passing behind the body) and frame-locked pieces sit in
FRONT (`"fixed": true`, e.g. curtains on "movie"). `joins` makes the world
jump with each zoom cut (scaled by the face), `plate` swaps in a clean bg
for the span (e.g. the base render without a baked overlay), `soften`
(a light blur) matches the room's focus. Draw shapes with a soft contact
shadow so they stand on the table. Use full-frame scenes only when asked.

## Notes on the generator

- **Wipes** are two plain x moves (a mask wider than the frame, the scene
  inside moving the other way), with the mask's edge riding the centre of the
  cluster. Clip-path tweens are not interpolated reliably when HyperFrames
  seeks frames - do not go back to them.
- **Camera** keyframes scale and move each layer by its `depth` (parallax):
  back layers move less. Keep the push gentle (1.0 -> 1.3).
- **Props** on `palm` sit just above the palm centre (0.55 hand size up) and
  are sized in hand sizes; on `face` / `chest` in face widths. `bob` adds a
  small float; `swap` changes the drawing at a time.
- **Rain** is seeded: most items pile at the bottom, the rest in a top band,
  nothing inside `keep_free`. Same seed = same render.
- Everything follows the HyperFrames contract (paused timeline, no random
  without a seed); edit story.json and run the generator again rather than
  editing the HTML by hand.

## Watercolour look (user, 2026-11-30)

Flat SVG fills read as "ništa posebno". The look the user wants is a
**watercolour** painting (like the fig in the Hannah Fry reel): colour drifting
between hues inside one shape, a darker pooled rim where the wash dried,
visible brush streaks following the form, cauliflower back-runs, ragged
edges, paper grain. Paint every asset with `scripts/watercolor.py`
(`Canvas.wash(mask, light, dark, mid, drift, streaks, ...)`, shapes from
`parse_path` / `ellipse_poly` / `mask_stroke`, `meridians()` for ribs) at the
same pixel size as the drawing it replaces, save PNG, point story.json at it.
Small items (< 150 px): fewer streaks, lower `streak_amt` and `grain`, or they
read as stripes / speckles. Layer a tree crown as 2-3 glazes (dark underside,
mid, light top). Example: Ideas `_rad/v11_paint/paint_v11.py`.

## Drawn people standing in the real room (user, 2026-12-01, Distance)

> **Now a skill of its own: `room-graphics`** (2026-12-02). Walking characters, door entrance / exit, per-frame
> masks, hi-res crops and the real sounds are there, as a phase-by-phase procedure with the working Distance code.
> Use it for any people / characters inside the filmed room; the notes below are the earlier static-family version.

When the story needs **people** (a family, a crowd, a team) around the
speaker, they must read as standing on the room's floor, gently alive -
not stickers floating behind the desk. The user rejected, in order: a
floating family that bobbed and rocked ("tresu se"), then a stiff one with
unclear feet ("ukočeni", "ne stoje nogama jasno na podu"). What works
(reference: `examples/room_family/family4.py`, built in the room's
reference frame and moved into each zoom shot):

**Characters.** Watercolour people from an image model (ElevenLabs creative
MCP, `creative_generate_image`, model `gemini-nano-banana-2.1`): all of them
in ONE image, full body, front view, a gap of white paper between each, the
same ground line, "no outlines, no cast shadows, no text", the muted palette
written out. Cut each from the paper by colour distance from the paper
colour, fill holes, and un-mix the paper out of the soft edge
(`examples/room_family/cutfam.py`).

**Perspective - size by the room, not by a guess.**
1. Pick a reference frame of the shot. Measure two things that stand on
   the floor at different depths with a known height (desk: front top edge
   and its feet; the speaker's feet). From them: horizon y and camera
   height; pixels per metre at a floor line `y_f` = `(y_f - horizon) / cam_h`.
2. Each figure gets a floor line `y_f` (where its feet are) and is scaled by
   `ppm(y_f) / ppm(reference line)`. Size cartoon people by **head size**
   (heads level with the speaker's head), not by real height - cartoon heads
   are huge, real-height sizing makes giants.
3. Put the feet where floor is **visible**: open floor beside the desk, in
   front of it. A figure "standing on" a desk leg or with its feet behind
   clutter reads as floating. Back-row people behind the desk show their legs
   under it (darken them ~30 % in the desk's shade); people whose legs a
   foreground object hides are fine if it is physically true.
4. **Contact shadow** under every pair of feet: a tight dark core right at
   the soles + a wider soft shade (alpha ~0.5 / 0.2), shrinking when the
   figure lifts.

**Occlusion - real things nearer than a figure stay in front.** Masks in
reference-frame coordinates, per figure (the desk slab and leg, laptop, a
phone on a tripod, a glass, a big foreground phone, the speaker's legs and
chair), applied to that figure only, figures composited far -> near. The
speaker's cutout (`remove-background`) goes in front of figures behind
them, not of ones in front. A baked label stays on top: mask = |this
render - the version without the label| > 22. If one object sits right
in front of a face, template-match it per shot to fine-align its mask -
a few px off shows the wall through the face.

**Framing.** One fixed transform per shot (the median of the per-frame
ORB similarity transforms inside each shot; shots split at picture jumps).
A per-frame transform makes the drawing jitter.

**Gentle life, never jitter.** Warp each figure in its own sprite with the
**feet planted**: weight shift (the upper body leans, displacement grows with
height^1.4), breathing (a tiny stretch), head tilt about the neck
(smoothstep weight above the neck line). Slow (0.15-0.35 Hz), each person
its own rhythm (two incommensurate sines), amplitudes ~1-2.5 % of the
height, 2-3.6 deg of head tilt. Reactions on the words: lean in and stay on
"tight / together", a small bounce on a name, a nod, everyone leans in on
"everyone". A lens-distortion beat: widen figures towards the frame edges
around their own feet - never a radial bulge, it lifts them off the floor.

**Hug / touching the speaker.** A new pose of the same character: edit the
ORIGINAL generated image (add it to the flow with
`creative_add_flow_asset_node`, then `creative_edit_image`, same model,
"keep everything identical, change ONLY this arm ...", say the side as
"the viewer's left / right"). Touching figures in the edit get split with
position + colour rules (watershed is unreliable on watercolour) and the
paper enclosed between fingers cleaned out (`cuthug.py`). Pose-to-pose
change (~5 frames) when the hug starts and ends. The hand follows the
speaker: track the head from the cutout (`shoulders.py`: head centre and
top in reference coords, median + gaussian smoothed), target = a fixed
offset onto the shoulder near the neck, and bend the arm towards it with a
displacement field that is 0 at the body and 1 at the palm. The arm is
drawn IN FRONT of the speaker, the body behind; the speaker's own hands
(cutout ∩ skin colour) stay in front of the drawn hand. Check first that
nothing real (a phone on a tripod) stands in front of the shoulder - if it
does, that person cuddles in (lean + head tilt) instead.

Walking needs real step drawings (or a video model on the figure alone on
white, cut out); warping one drawing cannot fake steps.
