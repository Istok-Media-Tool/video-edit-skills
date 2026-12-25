# ISTOK video-edit skills

Claude Code skills for editing talking-head reels (Instagram / TikTok / Shorts).
Record everything in one take, with mistakes and retakes. Claude cuts it by your
script, then adds zoom, captions, B-roll, close-ups, a title behind your head,
music that hits your key words, and chapter graphics, all in the **Istok
house style**.

> **For ISTOK course students only.** The repository is public so installing
> and updating is one command, but the skills are licensed only to people
> enrolled in the ISTOK course. See [LICENSE](LICENSE).

## Install

In Claude Code:

```
/plugin marketplace add Istok-Media-Tool/video-edit-skills
/plugin install video-edit@video-edit-skills
```

Then ask Claude: **"Check my setup for the video-edit skills."** It runs
`setup_check.py` and tells you what is missing and how to install it. It
installs nothing without your OK.

### Turn on auto-update (once)

1. In Claude Code type `/plugin`
2. Marketplaces → `video-edit-skills` → **Enable auto-update**

New versions then download when Claude Code starts. To update by hand:
`/plugin marketplace update video-edit-skills`

## What you need

- **macOS** (Apple Silicon or Intel). Captions are checked against faces with
  Apple Vision and video is encoded with Apple VideoToolbox, so Windows and
  Linux are not supported yet.
- [Homebrew](https://brew.sh), then:
  `brew install ffmpeg ffmpeg-full rubberband node` and `brew install --cask font-inter`
- Xcode Command Line Tools: `xcode-select --install`
- Python 3.9+ with `numpy`, `scipy`, `opencv-python`
- For the title behind the head, chapter cards, scrapbook and illustrated story: the HyperFrames
  skills and CLI (`npx hyperframes`)

## Transcription (recommended: an ElevenLabs key)

Speech is transcribed in this order: **ElevenLabs** Scribe v2, then **Groq**
Whisper, then local Whisper. With a key, a transcript takes seconds instead of
minutes. One of the two keys is enough, and the free plans are fine.

The language is detected automatically. Any language works, and Serbian always
comes out in Latin script.

1. Create a key:
   - ElevenLabs: [elevenlabs.io/app/settings/api-keys](https://elevenlabs.io/app/settings/api-keys)
     → Create API Key, enable Speech to Text. Copy the key that starts with `sk_`
     (it is shown only once).
   - Groq: [console.groq.com/keys](https://console.groq.com/keys) → Create API Key
     (starts with `gsk_`).
2. Tell Claude: **"Open a window so I can enter my ElevenLabs key"** (or Groq key).
   Paste the key into that window, **never into the chat**. It is stored only on
   your computer (`~/.config/elevenlabs/api_key` or `~/.config/groq/api_key`).

Without a key everything still works, only slower, through local
[Whisper](https://github.com/openai/whisper): `pip install -U openai-whisper`.

## What's inside

| Skill | What it does |
|---|---|
| `istok` | **the whole edit in one go** - say "apply the istok skill" (or "primeni istok skill") and Claude runs every skill below in order and renders the whole video with its own choices; then the editor opens so you change what you want and it renders again; "open the edit visualizer" shows, full screen, how the reel was put together (media bins, clips flying onto a timeline, the finished reel playing) |
| `script` | writes the script before you film (the Yellow Bird method): researches the story for twists and for unusual objects, props and visual proofs, gives you the lists, then builds a scenario with a microhook about every 10 s, a twist and a props list, and checks the gaps |
| `series-reference` | adds ONE reference to a series people are watching right now (Netflix's official weekly Top 10, HBO / Max hits checked by search) where the script has room and the show explains the point better - scores every candidate, says "no reference" when nothing is strong enough, writes the line, the tag and a visual with no footage or logos |
| `storyboard` | plans the shoot from any script: 10-14 frames of YOU (from one photo of you where you film) with the real props, as a comic strip with the spoken line in speech bubbles; a shooting plan grouped by camera setup (front, close inserts, top-down, location) with camera / light / sound and, for every setup, a cartoon bird's-eye view of the room to scale (you, the phone on its tripod 2-3 m away with the zoom, the COB light pointing into a white wall, the monitor close to you - each one circled) plus the iPhone screen with the zoom button to tap, and a how-to-film basics box; the order of the day and a tick-off checklist that works on the phone and prints. Works with an image tool (ElevenLabs, fal) or without one |
| `basic` | cuts a raw take by the script (transcription + silence detection), picks the best take of every repeated line, tight pacing, checks every render |
| `plan-editor` | interactive editor in the browser: zoom by word, caption fixes, B-roll, close-up sliders, takes side by side, title, music places |
| `zoom` | content-driven punch-in zoom, centred on the face, never cutting off what you show |
| `subtitle` | phrase captions (ASS + libass) that break where you pause and never cover a face |
| `title-behind` | a huge title behind your head (you are cut out in front of it) |
| `music` | finds tracks, rearranges them so the strongest moments land on your key words, ends on the track's own final chord, mixes under the voice |
| `chapter-cards` | one planned card system for the parts of the video, with a timeline |
| `scrapbook` | TikTok "scrapbook" look around the head: cut-out letters, a paper note, marker doodles that follow the head through zooms |
| `illustrated-story` | one hand-drawn world told with you: drawn scenes wiped in by leaves, signs that pop on your words, a character flying out of the drawing, an object on your palm that follows your hand |
| `room-graphics` | drawn watercolour characters that live in the real room: they walk in through the real door, stand on the floor at the right size, go behind the desk and the speaker, react to your words, walk out - with real steps and small sounds |
| `akvarel-stil` | the one graphics look for every video: watercolour puppets in the band-painting hand, with the painting code and a reference |

## Website skill (web-design plugin)

```
/plugin install web-design@video-edit-skills
```

Say **"napravi sajt"** / **"make a website"**. Claude will not build anything
until it has the brief: who you are and your true facts, your own words and
tone, inspiration (it sends you to Pinterest with exact searches, or finds
candidates itself and opens a page where you click what you like and what
you don't), your photos - or scenes of you generated from 3-5 photos, which
needs an image tool connected (fal or ElevenLabs) - your sign or logo, and
what visitors should do. It writes `brief.md`, you say OK, then it builds,
checks on desktop and phone, and publishes on Vercel when you ask.

## Brand skills (brand plugin)

```
/plugin install brand@video-edit-skills
```

Say **"smisli ime za moj brend"** / **"find a name for my brand"**. Claude
first looks at what every competitor in your field is called and shows where
they all sound the same, writes ten bad names, asks the naming questions, then
proposes names across the name types (no abbreviations, no Greek gods, no
"Best"). The shortlist is shown in context - on a sign, a post, a pack, in a
sentence - scored in a 1-10 table, and checked for meanings, trademarks,
domain and handle. With the Istok Studio connector, the chosen name and its
story are written into your brand.

Say **"napravi brend identitet"** / **"make a brand identity"**. Claude reads
what the brand already has, finds one idea nobody else could use, shows 2-3
directions on your own posts, then builds the logo, colours, type, pictures and
6-10 post templates. Everything lands on the brand's page in Istok Studio, where
each template has a button that opens Claude or ChatGPT with a prompt for that post.

## Your own style

The skills follow the Istok house style (summary: `video-edit/skills/basic/STYLE.md`). When
you tell Claude a lasting preference ("always bigger captions", "no music on my
videos"), it writes it to `~/.config/video-edit/style.md`, and from then on your
rules win over the house style.

The plan editor is in English. For Serbian, put `{"ui_language": "sr"}` in
`~/.config/video-edit/settings.json`.

## How to use it

Just talk to Claude, in any language. The fastest way: give it the raw
video and the script and say **"apply the istok skill"** - it does the
whole edit and sends you the video, then opens the editor for your changes.
No video yet? Say **"write a script"** with your idea or story, then **"make a storyboard"** for the frames and the shooting plan (or just the storyboard for a script you already have). Or ask
for one step at a time:

- "I recorded the video in one take, cut it by the script" (attach the video and script)
- "Open the editor", "add zoom", "add captions", "put B-roll here"
- "Put the title MODA behind my head"
- "Add music that hits the punchline"
- "Make a card for each part"
- "Make an illustrated story: lemons, a drawn city, a lemon on my palm"
