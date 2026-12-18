# Distance family scene - the working code (v32, 2026-12-02)

Copied from `<your project>/Distance/_rad/g1` (and `_rad/sfx_*`, `_rad/titl`).
Paths inside are Distance's (`../../Distance_edit_v6.mp4`, frames 2511-3588 at 30 fps, ref frame 95.0 s) -
adapt them; the logic is what's reusable. Order = the order of work (SKILL.md phases).

| phase | file | what it does |
|---|---|---|
| 1 | `align2.py` | ref -> frame similarity fitted ONLY on the room plane (speaker, near objects, labels masked), ORB + RANSAC + LK refine -> `align_ext.json` |
| 1 | `track.py` | **use this**: per shot median similarity + per-frame phase-correlation drift, picture never warped -> `track.json` (`ref2stab`) |
| 1 | `stabilize.py` | superseded (warped the picture onto a fixed framing); kept for the shot splitting / label-restore idea |
| 1 | `cleanplate.py` | empty-room plate behind the speaker (median of unmasked pixels) |
| 1 | `door.py` | the real door leaf as a hinged, rectified texture: `leaf(theta)` 0 closed .. 1 open, plate without the leaf; same floor model |
| 2 | `bref_mps.py` | BiRefNet-portrait on MPS, backwards, resumable (generic version: `../../scripts/person_mask.py`) |
| 2 | `handtrack.py` | MediaPipe pose + hands per frame -> `hands.json` |
| 2 | `armmatte.py` | animated arm / hand matte from the landmarks -> `am2/` |
| 2 | `istok_matte.py` | per-segment clean plate difference + person mask -> `am/` (older; final = am2 + BiRefNet + shoulder fill) |
| 3 | `paint_family.py` | the family repainted in the course watercolour hand (`illustrated-story/scripts/watercolor.py`), standing poses |
| 3 | `paint_rig.py` | the same people as jointed puppets: torso + limb segments with pivots, `rig.json` |
| 3 | `sr_sprites.py` | Swin2SR x4 of the rig -> `rig_hr/` (generic: `../../scripts/upscale_sprites.py`) |
| 4-5 | `family5.py` | **the core**: floor model (YH, CAM, F, ppm, to_floor/to_img), occluder polygons (OCC, SOFA, DOORWAY), WALKS / EXITS / `plan_steps` / WALKDIR / LONGW, puppet posing, idle life, reactions, hug, `compose(n, frame)` far -> near |
| 4 | `walkcheck.py` | every frame: feet on visible floor, not on the bed / behind the door leaf; prints bad frames |
| 4 | `entercheck.py` | entrance: pairwise floor distance (>= 0.5 m) + screen overlap |
| 4 | `exitcheck.py` | exit: same + everyone really gone through the door by the cut |
| 5 | `door_render.py` | renders the door opening / closing range (-> `door19.mp4`) |
| 5 | `range_render.py` | `A=.. B=.. OUT=..` renders only a frame range of `family5.compose` (patches) |
| 6 | `cu_hires.py` | crops / close-ups at hi-res: patches family5 source (HIRES), `G = Zs @ Mst @ D`, `rig_hr`, occluders + matte warped by the crop, `hug_keep`; CU list `(t0, t1, who|None, zoom, dx, dy)` |
| 5-7 | `mux30.sh` | everything muxed by frame number onto the master (`setpts=PTS+N/30/TB`, `overlay enable=between(n,a,b)`) + audio: old tracks subtracted (`volume=-1`), new added, `amix normalize=0` |
| 7 | `sfx_steps.py` | footsteps from the planner's own step times (onsets of real walk recordings, per-person pitch, depth level, pan) |
| 7 | `sfx_dialog.py` | short voice lines + laughs placed in the room (bandpass + early reflection) |
| 8 | `captions_blackbox.py` | captions in the course identity with black rounded boxes, edges snapped to cuts, writes `caps_edges.txt` |

Final numbers worth reusing: YH 193, CAM 1.68, F 1129; kids ~0.75 of adult head-scaled size; entrance spacing
0.7-0.9 s; release 0.35 s; family crop zoom 2.09, 3 s, FIX (966, 353); kids close-up 2.6x, 0.5 s.
