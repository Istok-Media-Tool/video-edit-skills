---
name: istok
description: The whole ISTOK edit in one go - apply EVERY video-edit skill of this package to a raw talking-head recording, in the Istok house style, from the raw take to the delivered reel - cut by script with retakes chosen (basic), zoom (zoom), phrase captions (subtitle), Claude's own plan rendered straight away and the editor opened AFTER the first render for any changes (plan-editor), a title behind the head (title-behind), music that hits the key words and ends on its final chord (music), chapter cards or scrapbook when the video has parts (chapter-cards / scrapbook), an illustrated story when one drawn world fits the topic (illustrated-story), then render, mix, check and deliver. Use it whenever the user says "primeni istok skill", "primeni istok", "istok skill", "uradi istok", "istok montaža", "uradi sve", "odradi ceo video", "apply the istok skill", "apply istok", "do the istok edit", "full edit", or hands over a raw recording (and a script) asking for the complete edit rather than one step; also "otvori edit visualizer", "edit visualizer", "pokaži kako je montirano", "vizualizacija montaže", "open the edit visualizer" (the full-screen show of how the reel was assembled, see "Edit visualizer").
---

> `$SKILLS` below is the folder that holds this skill's folder: the parent of the base directory shown when the skill loads (the plugin's `skills/` folder).


# ISTOK - the whole edit, every skill

> **Style:** Istok house style by default (`basic/STYLE.md` in this package,
> `$SKILLS/basic/STYLE.md`). If `~/.config/video-edit/style.md` exists,
> read it first - the person's own rules there win over every house rule below.

"Primeni istok skill" means: take this recording all the way to a finished
reel with **every** skill of the package. This page is only the order and
the hand-offs - the how lives in each skill. **Read each skill's SKILL.md
when you reach its step** (they sit next to this one: `../basic/`,
`../zoom/`, ...) and follow it exactly; do not work from memory.

Every skill is applied or **explicitly** set aside with the reason, said to
the person ("no chapter cards: the video has no parts"). Nothing is
skipped silently.

**Render first, editor after (user, 2026-12-02).** In the istok edit Claude
decides everything itself - takes, zoom, caption text and position, title,
music places, the track, graphics - renders the whole video straight away,
and only THEN opens the plan-editor with that plan loaded, so the person
changes what they don't like and the video is rendered again. Do not stop
to show the plan in the editor before the first render. Every choice Claude
made on its own is listed in the delivery note (which take, which track and
why), so the person knows what to look at.

## Before starting

0. Nothing filmed yet, only an idea or a story? Write the script first
   with the **script** skill (Yellow Bird method); its `.spoken.txt` is
   the script for step 1 and its props list goes to the shoot.
1. Inputs: the raw recording, and the script if there is one (without a
   script, basic cuts the retakes by the transcript).
   Ask only for what is missing. Note B-roll / photos / music the person
   already gave.
2. First time on this machine, or a "not found": run the basic skill's
   `scripts/setup_check.py` (the `basic` folder next to this skill's folder)
   - install only what the person says yes to.
3. Make one work folder for the video next to the source (`<name>_istok/`)
   and keep every step's files there; versions are `_v1`, `_v2`, never
   overwritten.
4. Put the plan below on the task list (one item per step), so the person
   sees where the edit is.

## The order

| # | Step | Skill | Output |
|---|---|---|---|
| 1 | Cut by the script: transcription, bursts, edit plan written out (in the delivery note, not waited on), tight pacing, word edges guarded | **basic** | cut + `selections`, word times |
| 2 | Retakes: for every sentence said more than once Claude picks the best take itself (complete, clean, best delivery; usually the last full one) and notes the choice; the alternatives go to the editor's Takes mode for after the render | **basic** | selections + takes list |
| 3 | Head position per clip, the wide 1.0× frame, a zoom proposal on content words, objects the speaker shows kept whole | **zoom** | pos.json, plan.json, zcrops / wide |
| 4 | First render of the cut, its word times and clip durations | **zoom** (`word_times.py`) | render, words.json |
| 5 | Phrase captions: hook card, body cards, ONE emphasis term, line breaks where a person pauses | **subtitle** | captions.ass |
| 6 | Title behind the head: write the hook (big number / word + 1-2 lines) from the first sentence; it goes into the plan's Naslov, changeable in the editor after the render | **title-behind** (plan) | title text |
| 7 | Music places: set 1-2 poenta, 1-2 promena, 2-5 naglasak on the story | **music** step 0 | accents |
| 8 | Music: Epidemic Sound search, map, rank (closure counts), arrange the top 3, verify each; Claude takes the best-ranked one (B and C stay ready for the editor) | **music** steps 1-5 | music.json, arr_*.wav |
| 9 | Graphics: if the video moves through eras / steps / topics, chapter cards **or** scrapbook; if its topic has one thing that can be drawn (a fruit, a city, a tool), an illustrated story (drawn characters walking / standing INSIDE the filmed room: **room-graphics**). One graphic look per video; otherwise set aside and say why | **chapter-cards** / **scrapbook** / **illustrated-story** | parts.json or story beats |
| 10 | Write the whole plan (the same plan files the editor uses: zoom, captions text + position, B-roll, Naslov, Close-up, chosen takes, Muzika) - no editor round yet | **plan-editor** (plan files) | plan_reply.txt (Claude's) |
| 11 | (after the editor only) If the person moved the music places: re-rank / re-arrange and render the next version | **music** | new arrangement |
| 12 | Render the plan: zoom, B-roll, overlays, captions off faces; look at the check sheet | **plan-editor** (`render_from_plan.py`) | out_vN.mp4, sheet.jpg |
| 13 | Title behind the head on the wide first clip (captions that repeat it dropped), then cards / scrapbook / illustrated story if step 9 chose one | **title-behind**, **chapter-cards** / **scrapbook** / **illustrated-story** | graphics composite |
| 14 | Sound effects where the music has nothing, then the mix: bed under the voice, closure on the final chord, Broadcast master, -14 LUFS | **music** steps 7-8 | mixed master |
| 15 | `check_video.py` on the final (cuts, edges, captions) until "OK - nothing found"; share copy; send | **basic** | `<name>_vN.mp4`, `_share.mp4` |

Steps 1-15 run through without stopping for approval. After delivery the
plan-editor opens with Claude's plan and every alternative loaded (other
takes, music B / C) - the person changes what
they want there, sends it, and steps 12-15 run again (new version, `_v2`).

## Rules that hold across the steps

- **Render first, review after.** Claude's plan is rendered without an
  editor stop; the editor comes after the first render, for changes. A
  change asked in chat is applied to the plan and rendered as the next
  version.
- **Every render is checked** (basic, "Check every render") before it is
  sent - also intermediate ones.
- **The music ends on the track's own final chord**, never a fade or a
  cut; the speaker's silent look into the camera at the end is the tail.
- **Encoder:** the hardware encoder of the machine (VideoToolbox on a Mac,
  basic "Encoder"). Masters stay full quality; the share copy is separate.
- **Captions never cover a face** (subtitle Step 6b); the title and cards
  sit in the free slot of every shot, inside Instagram's safe zone.
- **Text breaks** where a person would pause (basic, "Line breaks").
- If a step fails or a tool is missing, stop at that step, say what and
  why, fix it (or ask), and continue - do not drop the step.

## Edit visualizer - show how the reel was put together

A full-screen "editing software" shot of about 8 s for a reel or a demo (the user
asked for it on the ajvar reel, 2026-12-16; this exact look is approved - keep it,
flat 2D, no 3D or vortex): two media bins (left / right) with every piece as a
looping tile, an invisible hand lifts each clip out and glides it onto its track
of a timeline that builds up (V3 generated / graphics, V2 inserts, V1 a-roll, then
voice, music, SFX), the PROGRAM monitor above shows each clip as it lands, and the
finished reel plays at the end with "Montaža gotova". A "↻ Ponovi animaciju"
button (or R) replays it. Tried and rejected: a real-time 74 s mind-map, a 3D
vortex, a "train" of clips racing around the screen.

When the user says "otvori edit visualizer" (or wants to show how an edit was made):

1. Write `edit_map.json` in the work folder: `project`, `render` (the final edit
   WITHOUT captions), `final` (the delivered reel), `music` {name, start},
   `sfx`, and `pieces` - every non-a-roll piece in OUTPUT seconds with `kind`
   (ZOOM, CU, BROLL, SCREEN, STUDIO, STILL, FAL, GFX), a short UPPERCASE `label`
   and `src` (the source file, "file @ 12.8s" for inserts). Take the times from
   the build / plan files (overlays, inserts, zoom selections, B-roll ranges);
   the gaps become a-roll automatically. Format in `visualizer/make_visualizer.py`.
2. `python3 $SKILLS/istok/visualizer/make_visualizer.py edit_map.json visualizer/`
   (cuts 270x480 and 540x960 loops, the 720p final, the loudness envelope).
3. Open it full screen: `$SKILLS/istok/visualizer/open_visualizer.sh visualizer/`
   (a separate Chrome window in kiosk mode, autoplays; `... visualizer/ 6` = 6 s).
   Never quit the user's main Chrome to reopen it - Cmd+Q in the kiosk window
   closes only that window.
4. For a link (demo on another computer): deploy the folder to Vercel,
   `cd visualizer && vercel deploy --prod --yes --name <project>-edit-visualizer`
   (in the user's team), and give `https://<project>-edit-visualizer.vercel.app/?auto`.
   Check the link plays before sending it.

## Delivering

Send the final with SendUserFile (`display: render`), open the plan-editor
with the plan behind it for changes, and say in a few lines what each skill
did on this video: cut from X to Y, N zoom changes, the title, the track
and where it hits, cards / graphics or why none. Name every choice Claude
made alone (which take of each repeated sentence, which track and why it
won) and anything set aside.
Keep every version in the work folder.
