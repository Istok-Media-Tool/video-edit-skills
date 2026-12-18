---
name: room-graphics
description: Drawn watercolour characters that LIVE IN THE REAL ROOM of a talking-head shot - they walk in through the real door with real planted steps, stand on the floor at the right size, go behind the desk / bed / phone / the speaker and in front of what is behind them, react to the words (lean in, hug the speaker, cheer), walk out at the end, with crops / close-ups that stay sharp, small real sounds (steps, a door, laughs, a bell, short voice lines) and captions. The full procedure that took Istok's "Distance" family scene to the approved look (v32, 2026-12-02) - measure the room and the camera, per-frame masks, Nano Banana characters as jointed watercolour puppets, a walk planner with per-frame collision checks, layered compositing, patch renders, sound, checks. Use whenever drawn people / animals / objects must stand, walk or act inside the filmed room around the speaker, e.g. "nacrtani ljudi u sobi", "porodica oko mene", "neka uđu kroz vrata", "da me zagrle", "da izađu iz sobe", "treba grafika u lekciji", "grafika u prostoru", "likovi hodaju po sobi", "kao u Distance lekciji". For drawn worlds / cutaways / signs see illustrated-story; this skill is the in-room part.
---

# Room graphics - drawn characters living in the real room

## Why this skill exists

On Istok's "Distance" lesson (mini course, 2026-11-30 .. 12-02) a watercolour
family walks into the real room, stands around the speaker, hugs him, cheers,
and walks out. It took ~32 versions, because every rule below was learned from
a rejection: floating stickers, giants, feet on the bed, people walking through
each other, turning weirdly on the way in, vanishing instead of leaving, blurry
close-ups, "slop" whooshes. This skill is the order of work that gets to the
approved result in 2-3 versions instead of 30. Follow the phases in order; each
one ends with a CHECK that must pass before the next one starts.

Reference implementation (the real, working code of Distance) is in
`reference/distance/` - see its `README.md` for which file does what. Copy and
adapt it; don't rewrite from scratch. Generic, ready tools are in `scripts/`.

## Phase 0 - beats first, small (ask the user once)

Before any pixel: a short table the user approves - time (word), what the
characters do, which sound. Example (Distance): enter through the door one by
one (86-90 s) -> stand in place, idle life -> aunt rubs his shoulder on "tight"
-> everyone leans in on "everyone" -> kids cheer on "laugh" -> hug -> all walk
out (115.5-119.5 s). Few, strong beats. Don't overload (user: graphics only
where they carry the story). Every character action lands ON a word.

## Phase 1 - measure the room and the camera (never guess)

1. **Shots and a reference frame.** Split the span into shots at picture jumps
   (zoom changes, cuts) -> `shots.json`. Pick ONE reference frame (wide, sharp,
   nobody moving); everything (floor, masks, paths) lives in its coordinates.
2. **Tracking, not warping.** Per frame a similarity `ref2stab`: the median
   similarity of the shot (ORB) + a per-frame phase-correlation drift for the
   handheld / punch-in breathing (`track.py`, `align2.py`). The camera picture
   is NEVER warped - the drawing is moved into each frame. A per-frame ORB
   transform alone jitters; median-per-shot + drift doesn't.
3. **Floor model.** From two things standing on the floor at different depths
   with known heights (desk front edge + its feet, the speaker's feet): horizon
   `YH`, camera height `CAM`, focal `F`. Then `ppm(y) = (y - YH) / CAM` pixels
   per metre at floor line y, `to_floor(x, y)` / `to_img(X, Z)` for walking in
   metres. Walls: a line `wall_y(x)` where the floor meets the back wall. Distance:
   YH 193, CAM 1.68, F 1129, `wall_y(x) = 700 + (x - 1556) * 0.42`.
4. **Occluders** = polygons (reference coords) of every real thing that can be
   in front of a character: desk slab + legs, laptop, phone on tripod, glass,
   big foreground phone, the speaker's legs / chair, bed / sofa, the door leaf
   and doorway. Keep them as separate named masks (`OCC`, `SOFA`, `DOORWAY`,
   door-leaf bottom line), so each character gets only what is physically in
   front of IT (`OCC_P = max(OCC, SOFA)` for people behind the sofa line).
   A baked label stays on top: mask = |render - render without label| > 22.
5. **Clean plate** of the empty room where characters will stand in front of
   things that move (`cleanplate.py`), and the door: the real door leaf as its
   own layer (`door.py`) so it can open / close on the entrance and the exit.

CHECK: a contact sheet - every mask outlined on 6 frames across the span
(all shots). Every outline on its object within ~3 px. Fix before going on.

## Phase 2 - the speaker's matte, one mask per frame

The speaker must stay in front of everyone behind him, every frame, hair and
fast hands included.
- `scripts/person_mask.py` - BiRefNet-portrait on the Apple GPU (PyTorch MPS
  fp16, ~1 s/frame; ONNX CPU was 15 s, CoreML hung). Crop around the shoulders,
  `--largest` drops a phone screen showing the same person. Resumable; two runs
  from both ends (`--reverse`) halve the time.
- Plus MediaPipe arms (`handtrack.py`, `armmatte.py`) dilated 5x5 for fast hands
  that blur, plus a shoulder fill from the tracked shoulder line (`istok_matte.py`).
  `al = max(birefnet, arms, shoulders)`.
- `hug_keep` (for a hug): the speaker's skin-colour hands + below-shoulder zone,
  kept IN FRONT of the drawn arm.

CHECK: 10 frames with the matte as a red tint, the worst ones (fast hand,
turned head, white shirt on white wall). No holes, no wall halo.

## Phase 3 - characters (Nano Banana -> jointed watercolour puppets)

1. **Design**: ElevenLabs creative MCP, `creative_generate_image`, model
   `gemini-nano-banana-2.1`. ALL characters in ONE image (one palette, one hand),
   full body, front view, white paper between them, same ground line, "no
   outlines, no cast shadows, no text", the muted palette written out. Show the
   sheet to the user before building anything. Faces simple and friendly; the
   user rejected big detailed face close-ups ("loši").
2. **Static character** (only stands): cut from the paper by colour distance,
   un-mix the paper from the soft edge (`illustrated-story/examples/room_family/cutfam.py`).
3. **Walking character -> jointed puppet** (`paint_rig.py`, `rig.json`): torso +
   head without limbs, then upper arm / forearm / hand and thigh / shin / foot as
   separate sprites, each with its pivot, side view AND front view, all painted
   in the same watercolour hand (`illustrated-story/scripts/watercolor.py`). Warping
   one drawing cannot fake steps - the user saw it immediately.
4. **Size by the head**, not real height: heads about level with the speaker's
   head at the same depth (cartoon heads are big; real-height sizing = giants).
   Kids ~0.75 of an adult. Scale = `ppm(feet_y) / ppm(ref_y)`.
5. **Hi-res sprites for crops**: `scripts/upscale_sprites.py rig/ rig_hr/`
   (Swin2SR x4, once). A crop of the 1080p composite is never good enough.

CHECK: one still per character at its spot, at 100 %, next to the speaker -
size, feet on visible floor, colours of one family.

## Phase 4 - motion (the walk planner + per-frame checks)

**Walks** (`family5.py`: `WALKS`, `plan_steps`): each walk = `(t0, waypoints in
image px [, (step-length mul, step-time mul)])`. The planner converts to floor
metres, lays real steps with PLANTED feet (the stance foot doesn't slide; the
body moves over it), heel-toe, arm swing opposite to legs, a small bob.
Rules that came from rejections:
- **One facing per walk** (`WALKDIR`): a person walking in goes straight and
  never flips left/right mid-walk ("nemoj da se okreću čudno"). Side view while
  walking a long stretch (`LONGW`), front view when standing.
- **Enter one by one**, the one going farthest first, ~0.7-0.9 s apart, the
  same pace on a shared path, ≥ 0.5 m between any two at every frame
  (`entercheck.py`). Never overlapping on screen in an ugly way.
- **Few, gentle waypoints** with margin around objects (door frame, bed edge,
  desk); feet never on the bed, never behind the door leaf (`walkcheck.py`,
  every frame: is the foot on visible floor, not inside an occluder footprint?).
- **Arrive before the next beat** (standing still ≥ 0.5 s before a reaction).
- **The door**: opens before the first one enters, closes after the last one
  leaves (`door_render.py`) - a real door sound with it.
- **Idle life** when standing: weight shift, breathing, head tilt, each person
  its own slow rhythm (0.15-0.35 Hz, 1-2.5 % of height); never bobbing / shaking.
- **Reactions ON words**: rub on "tight", lean in on "everyone", kids' cheer
  (arms up, little jumps) on "laugh", grandpa's gesture on his line.
- **Hug**: arm drawn in front of the speaker, body behind, the speaker's hands
  in front of the drawn hand (`hug_keep`); hand target follows the tracked
  shoulder. Release smoothly (~0.35 s) before walking out.
- **Exit**: they don't vanish - release, turn once, walk out through the door
  in a sensible order (nearest to the door first), door closes (`EXITS`,
  `exitcheck.py`).

CHECK: `walkcheck.py`, `entercheck.py`, `exitcheck.py` print every bad frame;
zero bad frames (a few px of a foot behind the bed edge is OK only if the bed
really hides it). Then a contact sheet every 0.5 s of the entrance and the exit.

## Phase 5 - composite (far -> near, per character)

Per frame, characters sorted by floor depth (far first). For each:
`layer *= (1 - its occluders) * (1 - speaker al if it is behind him)`;
contact shadow under the feet (tight core 0.5 + soft 0.2, shrinking on lifts);
legs behind the desk darkened ~30 % in its shade. The door leaf layer goes
over people who are behind it. Then the speaker matte, then baked labels.
- The Python compositor (`family5.py`) is the tool for people in the room.
  HyperFrames (`illustrated-story/scripts/make_story.py`, `render --gpu`) is for
  drawn worlds, signs, props and cutaways - not for occlusion-heavy room scenes.
- **Patch renders**: render only the frame range that changed
  (`range_render.py`, env A, B, OUT) and mux everything by frame number onto the
  last master (`mux30.sh`: `setpts=PTS+N/30/TB`, `overlay=enable='between(n,a,b)'`).
  Never re-render 30 s for a 4 s fix.

## Phase 6 - shots: wide + the "family crop"

What the user approved: mostly the WIDE shot, plus a medium **family crop**
(zoom ~2.1 on the group, 3 s, 2-3 times, always interleaved with the wide
shot), and one 0.5 s close-up of the kids on their cheer. No giant face
close-ups, never several close-ups in a row.
Crops are rendered at hi-res (`cu_hires.py`): the camera frame warped by the
crop with Lanczos + light unsharp, the characters drawn straight from `rig_hr`
with `G = Zs @ Mst @ D`, occluders and the speaker matte warped by the same
crop. Never crop the finished 1080p composite (blurry drawings).
Every cut snapped to the beat; caption edges and overlay edges within 6 frames
of a cut snapped onto it.

## Phase 7 - sound: small, real, elegant (always)

The user, every time: the drawing gets the REAL sounds of what it does, quiet
and elegant - never a whoosh, pop, swish, sparkle, riser or walla ("slop").
- **Steps**: one sound per planned foot plant, from the planner's own step
  times (`sfx_steps.py`): a different take per step, pitched per person (kids
  higher), level by depth (farther = quieter), panned by x, +10 dB so they are
  heard, limited to -9 dB. Separate tracks for entrance / exit.
- **Door**: handle + open on the entrance, close after the last one out.
- **Voices**: short lines (a kid's "yay", a laugh, grandpa's "hm-hm") with
  ElevenLabs TTS (`creative_generate_speech`), made to sound in the room:
  bandpass 140-6500 Hz + a 23 ms reflection, peaks ≤ -15 dB (`sfx_dialog.py`).
- **Small accents** where it fits the story: kids' laughs, a little bell.
- Sources: Epidemic `SearchSoundEffects` / `DownloadSoundEffect` (real foley),
  ElevenLabs speech. Mix with `amix normalize=0` (the voice is never touched).
- Changing a sound track later: subtract the old track by phase inversion
  (`volume=-1`) and add the new one on the master's audio - no full remix.

## Phase 8 - verify and deliver

- Contact sheets of every beat; `basic/scripts/check_video.py` with `--edges`
  (overlay and crop edges) and `--cuts` - only "OK - nothing found" goes out.
- Captions if asked: course identity (white Inter Bold), black rounded boxes
  (`captions_blackbox.py`: fill (0,0,0,215), PX 0.40·size, PY 0.24·size,
  radius 0.18·size, lines touching), edges snapped onto cuts.
- New version every time (`..._v33.mp4`), never overwrite; VideoToolbox q75
  master / q85 intermediate / q65 share.
- Give the user a short excerpt (isečak) starting ~2 s before the action, in
  the lesson folder, plus the full lesson master.

## Hard-won user rules (Distance, 2026-11-30 .. 12-02)

| rule | the user's words / what it fixed |
|---|---|
| Characters stand ON the floor, sized by the room | "ne stoje nogama jasno na podu", giants |
| Real steps, planted feet - never a sliding drawing | "ukočeni", "lebde" |
| Gentle idle life, never bobbing | "tresu se" |
| Enter straight, one facing per walk, no overlaps | "nemoj da se okreću čudno ... idu pravo" |
| Leave through the door at the end, don't vanish | "da ne nestanu samo ... elegantnije" |
| Wide + family crop interleaved; no big face close-ups | "loši su close up ... previše je veliki" |
| Crops sharp: draw at hi-res, never crop the composite | blurry close-ups |
| Graphics behind / around the speaker, never restyle the frame | memory: graphics-behind-speaker-only |
| Small real sounds only, no slop whooshes | 2026-12-02 |
| Collect every fix, check with scans, ONE render | Distance went v12 -> v17 on piecemeal fixes |

## Time and expectations

Measuring + masks: ~1 h (masks run in the background, ~1 s/frame). Characters
and rig: ~1 h. Motion + checks: the longest part, iterate with the check scripts
and contact sheets, not with full renders. A 35 s scene renders in ~10 min
(patches in 1-2 min). Tell the user what is running and how long.

## Files

- `scripts/person_mask.py` - per-frame BiRefNet matte (MPS), resumable.
- `scripts/upscale_sprites.py` - Swin2SR x4 for RGBA sprites (crops / close-ups).
- `reference/distance/` - the complete working Distance code; `README.md` maps it.
- Related: `illustrated-story` (drawn worlds, HyperFrames, watercolour look,
  `examples/room_family` = the earlier static-family version), `kurs-identitet`
  (text), `basic` (check_video, VideoToolbox), `music` (bed under it).
