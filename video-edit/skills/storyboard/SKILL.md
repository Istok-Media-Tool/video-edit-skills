---
name: storyboard
description: Turn any reel script into a storyboard and a shooting plan that makes the shoot easy - 10-14 frames, each a photorealistic still of THE PERSON THEMSELVES (from one photo of them in the room where they film) with the real props, laid out as a comic strip (speech bubbles with the spoken line, story parts, the twist marked), plus a plan grouped by camera setup (front talking to camera, close inserts, top-down, location) with camera / light / sound for each, the order of the day, what is made in the edit instead of filmed, and a tick-off checklist for the shoot day that works on a phone and prints. Works with any image tool the person has (ElevenLabs, fal, ...) and without one (the plan and the strip with placeholders). Use whenever someone has a script, a scenario, a text or an idea ready and wants to plan the filming, e.g. "napravi storyboard", "storyboard za ovaj scenario", "plan snimanja", "plan kadrova", "kako da snimim ovo", "šta mi treba za snimanje", "lista kadrova", "shot list", "make a storyboard", "plan the shoot". The script skill hands its finished scenario here.
---

# Storyboard and shooting plan

The goal is a shoot that goes smoothly: the person sees their reel before
filming it - themselves, in their own room, with the real objects - and knows
exactly what to film from each camera position, what to buy or print, and in
what order. Talk to the person in their language; all labels on the page in
their language too.

## Step 1 - the script and the frames

Take whatever they have: a scenario from the **script** skill (with `[W:]`
`[T:]` `[V:]` `[PROOF:]` `[ON SCREEN:]` `[G:]` `[SHOT:]` `[SOUND:]` `[You ...]`
tags), a plain text, a transcript, or
an idea in a few lines (then write the spoken lines first, short, and show
them). Estimate the time of every line at ~2.9 words a second (the script
skill's `script_check.py` gives a timeline for a tagged scenario).

Cut it into **10-14 frames**: one per thing that is shown or done - every
object in the hands, every action, every proof (a printed page held, a video
on a phone shown into the camera), the twist - `[SHOT:]` sets the framing,
`[G:]` is a watercolour graphic drawn into the frame's notes - and a
stretch of plain talking shares a frame with the line around it. For a plain
text with no directions, find them yourself: what can the person hold, do or
show or prove at this line? Prefer a real object in the hands to a graphic,
and a proof printed or shown on a phone into the camera to one pasted on
screen (the script skill's ladder). For every
frame: `t` (time), `part` (4-6 story parts: hook, setup, the twist, payoff,
ending), `shot` (ECU / CU / MCU / MS / top-down / location / split screen),
`what` is filmed, `line` (the spoken words), `hooks` (`W:` written microhook,
`V:` visual, `PR:` proof, `T:` twist, `SC:` on screen), `props`.

## Step 2 - the person's photo

Ask for ONE photo: a vertical selfie or a photo of them sitting where they
will film, the room behind them, in the clothes they will wear. With it every
frame shows them, their room and their light, so the board is their real
shoot, not a stranger's. If they have none, make a stand-in presenter (age,
hair, clothes, a desk by a window) and say plainly that it is a stand-in.

## Step 3 - the frames (only with an image tool; price first)

Look at which image tools this session has and use the first that fits:
ElevenLabs, then fal as the backup, then none.

**ElevenLabs creative (`creative_*` tools)** - one flow for all frames:
1. The reference: their photo with `creative_upload_flow_reference` (or an
   asset node); a stand-in with one `gemini-nano-banana-2.1` image node,
   `model_parameters {"aspect_ratio": "9:16", "resolution": "1K"}`.
2. One `creative_add_flow_node` per frame: `node_type: image-generation`,
   `model_id: gemini-nano-banana-2.1`, the same `model_parameters`, and
   `connect_from: [<reference node>]` (it lands in the `images` port), so the
   face, clothes and room carry through. Don't use `creative_generate_image`
   for frames: it has no aspect setting and returns 16:9.
3. Price: `creative_run_flow_nodes` with `estimate_only: true` (~305 credits
   a frame with the reference, ~3,700 for 12, about $0.75). Tell the person
   the total, then run all frame nodes in one call, `generations_count: 1`.
   `gemini-3-pro-image` (~1,200 a frame) only if the face is lost.
4. Look at every result with `creative_get_generations` (up to 4 ids a call):
   same person, right objects, no extra fingers. Never retry by calling
   again (it charges twice); redo only a wrong frame, with a better prompt.

**fal (`mcp__fal__*`) - the backup**, when there are no ElevenLabs tools, or
ElevenLabs runs out of credits (`quota_exceeded`, even mid-run: frames already
made stay, the failed ones were not charged) - do only the missing frames:
1. The reference needs a public URL: their photo via `mcp__fal__upload_file`
   (or `request_upload`), or, if part of the board is done, the URL of a
   finished frame of the same person (it carries face, clothes and room just
   as well).
2. Model `fal-ai/nano-banana-pro/edit` (`recommend_model` with operation
   `image-edit`, preservation `identity`, aspect 9:16 confirms it; copy the
   endpoint exactly). Input: `prompt`, `image_urls: [<reference>]`,
   `aspect_ratio: "9:16"`, `resolution: "1K"`, `output_format: "jpeg"`.
3. Price: ~$0.15 a frame (~$1.80 for 12); tell the person before running.
4. One `submit_jobs` call with all frames (up to 8 per call), each with its
   own `index` = frame number and a `submission_key`; then `wait_for_jobs`
   with the returned handles (~15-30 s). Never resubmit to check a job.
5. Download every result next to `shots.json` (`fal/02.jpg`...) and set
   `"image": "fal/02.jpg"` (a path relative to `shots.json`): fal URLs
   expire, local files don't. Look at the frames before building the page.
Say in the subtitle which frames came from which tool.

**Another image tool:** an image-edit model that takes a reference image and a
9:16 aspect, the same prompts, price first the same way.

**No image tool:** skip the images. The page still works - each panel shows
the shot type and what is filmed on a blank frame - and say they can drop
their own test photos in later (`"image": "my_photos/03.jpg"`, run again).

**The prompt for every frame:** `Photorealistic vertical 9:16 phone-camera
still for a talking-head reel. The same person as in the reference image
(same face, hair, clothes), same room, same light.` + the shot: framing (ECU
of the hands, top-down on the table, MCU at eye level...), the exact objects
and what the hands do, `no readable text`. A location (a kiosk, a shop, a
street) keeps the same person and clothes. Newspapers and labels come out as
gibberish - fine for a storyboard; say so.

**Drawings only on request:** prefix `Film storyboard frame, loose pencil
sketch with soft grey wash on white paper, tall vertical portrait frame
(9:16) with a thin black border, no text, no letters.` (the page script crops
a drawn 9:16 frame out of a wide canvas).

## Step 4 - the shooting plan

Group the frames by CAMERA SETUP, not by time, so the person films
everything from one camera position before moving it. The usual four:
- **A - front, talking to camera:** the WHOLE script in 2-3 full passes (a
  flub is fixed by repeating the sentence; the **basic** skill picks the
  takes), MS at eye level in 4K so the **zoom** skill can punch in later;
  every prop in hand at the moment it is named; props laid out of frame in
  the order they appear; 3 s of looking into the lens after the last word.
- **B - close inserts low on the table:** CU / ECU of the hand actions,
  50/60 fps, the same light; record the real sound of an action (a slap,
  paper). A swap (flowers -> doll) = the same framing shot twice.
- **C - top-down:** cutting, measuring, laying things side by side; soft
  light with no hand shadow.
- **D - location** (kiosk, shop, street): ask permission first, lav mic, the
  same clothes, plus 10 s of the place without the person.
Drop a setup the script doesn't need. Per setup: `name`, `time`, `frames`,
`meta` {camera, light, sound}, `do` (numbered steps with the frame number),
`props`. Then `day` (A first in the best window light, B right after without
touching the light, C, then D), `post` (what is made in the edit and NOT
filmed: archive photos, quote cards, screenshots, each with its time; check
the rights) and `check` (the day-before list: print, buy, batteries, memory,
mic, same clothes, the script on a second screen).

## Step 5 - the page

Write `shots.json` (the full format is at the top of
`<this skill>/scripts/storyboard.py`): `title`, a short `page_title`,
`subtitle`, `labels` in the person's language, `shots`, `shoot`, and
optionally `sections_before` (idea, lists) / `sections_after` (props, edit
notes, sources). Run

    python3 <this skill>/scripts/storyboard.py shots.json --scenario <script>.md

(`--scenario` only for a tagged scenario file). One self-contained page,
read top to bottom: the comic strip (thick panels, a yellow caption with the
number and time, the shot type on the image, the spoken line in a speech
bubble, the hooks as coloured chips, the twist with a pink border and a
burst, a yellow caption opening each story part), then the shooting plan
(setup cards with thumbnails linking to the frames, the day, what is made in
the edit, the checklist with tick boxes that stay ticked on that device),
then the scenario and the lists. Sticky tabs jump between them; it works on a
phone (two panels a row) and prints cleanly (a print opens every box).
`--style watercolor` gives a soft watercolour look, only if asked. Look at
the page at desktop and phone width before sending.

Hand it over as a file, or publish it as a claude.ai Artifact
(`--artifact` writes the page without the html/head/body wrapper) so it
opens on the phone on the shoot day. Then say in a few lines: number of
frames and setups, the time it takes, what to buy / print, what the frames
cost, and anything that is a stand-in or unconfirmed.

## Rules

- The frames are a plan, not footage: never present an AI frame as a real
  photo, and say when the presenter is a stand-in.
- Price image generation before running it; never retry by calling again.
- The person's photo is used only for their own frames.
