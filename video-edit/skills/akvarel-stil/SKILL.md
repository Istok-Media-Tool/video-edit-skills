---
name: akvarel-stil
description: The ONE graphics aesthetic for all of Istok's videos (the English mini course, future lessons, reels) - watercolour puppets living in the real room, painted in the SoundMusic band hand. Approved by the user 2026-12-03 ("aj da definisemo estetiku grafika koju cemo uvek u buducnosti koristiti" -> "Da, sačuvaj"). Use EVERY time a drawn character, animal, object or illustrated scene is planned, painted, changed or reviewed in any video, e.g. "dodaj grafiku", "nacrtaj lika", "ubaci ilustraciju", "akvarel", "neki lik na stolu", "grafika u lekciji", "da bude u našem stilu". Works together with room-graphics (how to put it in the room), illustrated-story (drawn worlds / cutaways) and kurs-identitet (text).
---

> `$SKILLS` below is the folder that holds this skill's folder: the parent of the base directory shown when the skill loads (the plugin's `skills/` folder).


# Graphics aesthetic: watercolour puppets in the real room

Consistency matters more than anything else ("moraš da pratiš uvek isti stil koji imamo... bitna je
konzistentnost", 2026-12-03). Before painting anything, look at your own contact sheet of approved graphics, `ref/odobrene_grafike.jpg` (make it from your videos; not shipped in the package) (all 17
approved graphics of the course) and `ref/bend_referenca.png` (the band = the master reference).

## 1. One hand, always the same
- Paint with `$SKILLS/illustrated-story/scripts/watercolor.py` (Canvas, wash) using the band's
  wash defaults: `backrun 0.12, pool 0.4, rim 0.35, grain 0.08` (backrun ~0.04 on limbs, 0 on small details).
- Soft watercolour with paper grain. No black outlines, no ink lines, no flat vector look, no 3D.
- Muted earthy and blue-grey palette (values ~0.35-0.85). Start from the band palette in `ref/paint_band.py`:
  suit #7E8CA8/#5C6A88/#424C66, shirt #F2E6CC, trousers #A88470, skin #E6C2A2/#C89A7C/#9A7260,
  shoes #5E5048/#3A302A. No saturated, neon or "hi-vis" colours: even a hi-vis vest is a dusty mustard
  (#D2C48E/#B2A272/#80724E).
- One warmer accent per scene (the yellow bird, the glowing wands, a red beret).

## 2. Character shape
- Broad shoulders (torso ~2x head width), thick tapered limbs, small head, long legs, ellipse shoes.
- Minimal face: a nose bump and an ear, a hat / cap / hair. No drawn eyes, mouth or facial expression.
- Jointed puppet: separate torso, thigh, shin, upper arm, forearm + knee / elbow discs under the segments,
  so it can walk, sit, wave and turn. Profile figure faces left; the compositor mirrors it. Template:
  `ref/paint_marshal.py` (profile + back view + props), `ref/paint_band.py` (head(), limb(), palette).

## 3. Big, never timid
- Clearly readable: ~30 cm tall when it stands on the desk, a whole figure when it stands in the room.
- The small gramophone (SoundMusic v6) and the 22 cm marshaller (Monitor v8) were rejected for being small.
  Big scene-filling worlds (the Ideas avocado trees, the band) were approved.

## 4. Lives in the real room
- Stands on a real surface (desk, shelf, floor) or sits in the room behind Istok. Never floating in the air
  and never over his face (memory: labels-never-over-face, graphics-behind-speaker-only).
- Tracked to the camera (desk homography / ORB / ECC). Size comes from the real scale (distance to the horizon,
  calibrated on known objects). Cast shadow + contact shadow on the surface, and hands occlude it.
- Never restyle the whole frame. The real shot stays real; only the drawn things are watercolour.

## 5. Movement
- Enters and exits naturally: from the side of the frame, through a real door, climbing up over the desk's
  front edge, jumping off it. Never pops in or fades in like a ghost.
- Walks in profile with planted feet (no skating). Turns to the camera or to Istok only once it stops.
- Every action is tied to an exact spoken word: he says "exhausting", the marshaller sits down; "recipe",
  the chef opens the book.
- Calm and believable, slower rather than faster (the marshaller's wands at ~0.85 Hz, like a real one).

## 6. Short and rare
- 5-20 s per scene, 1-3 scenes per lesson, only where it illustrates the sentence being said.
- A lesson that argues against animation (Performance) gets none.

## 7. Sound
- Small, real sounds only: steps on wood, a book page, a chirp, a soft thud on landing.
- Panned with the character's x. Steps at about voice level above 1.5 kHz (-17 to -20 dB peak); -26 dB was
  "ne čuje se". No cartoon effects, no whooshes.

## 8. Text with graphics
- Follows kurs-identitet: white Inter Bold titles, light blue (188,244,249) subtitles, never a shadow.

## 9. Recurring characters
- A character can return across lessons (the yellow bird: Yellowbird -> WideClose). Reuse the same painted
  assets instead of redrawing them.

## Workflow reminders
- Procedure for characters in the room: room-graphics skill (measure the room, masks, puppet, walk planner,
  shadows, sound, checks).
- Collect all fixes, verify with scans / contact sheets, then do ONE render (memory: review-fix-in-one-pass).
- Before rendering, compare a still against `ref/bend_referenca.png` side by side: same hand, same
  proportions, same saturation? If not, repaint first.
- VideoToolbox for every encode; new version numbers, never overwrite a delivered master.
