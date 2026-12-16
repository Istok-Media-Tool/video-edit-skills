---
name: website
description: Build a website (one-page home or landing page) that does NOT look generic - by refusing to build until the brief is complete. First it interviews the person and collects everything a real designer would ask for - who the person or business is and the true facts about them, their own words and tone, inspiration and art direction (a folder of images, brands, sites they like), the photos (their own, or generated with an image tool such as fal / ElevenLabs from reference photos of the person), the sign or logo, the call to action and contact details, the domain - writes it all to brief.md and gets an OK. Only then it builds a hand-crafted static site (palette and fonts taken from the inspiration, copy written from the person's own words, generated scenes of the real person), checks it on desktop and phone, and can publish it on Vercel and hand it over. Use whenever someone wants a site, website, landing page, home page, personal or business page, portfolio page, e.g. "napravi sajt", "napravi mi sajt", "treba mi sajt", "web stranica", "landing stranica", "home stranica", "sajt za moj biznis", "sajt za klijenta", "make a website", "build a landing page".
---

> `$SKILLS` below is the folder that holds this skill's folder: the parent of the base directory shown when the skill loads (the plugin's `skills/` folder).


# WEBSITE - no brief, no site

Talk to the person in their language (often Serbian). Files the skill makes
for itself (`brief.md`, notes, prompts) are in English; the site's copy is in
the language of its visitors (ask if unclear).

## The principle

A generic ("slop") site happens when the model fills the gaps itself: it
invents the facts, picks a safe palette, writes "We help you grow" and puts
stock photos with icons in three cards. A site that feels expensive and
personal happens when the gaps are filled BY THE PERSON:

1. **Inspiration and art direction** - a mood they chose, not one you guessed.
2. **Real images** - their photos, or scenes generated from their own face.
3. **Their words** - what they do, what they stand for, how they talk.

So this skill has a **hard gate**: you do not write a single line of HTML or
generate a single image until the brief below is complete and the person has
said OK to it. If they say "just make something", explain in two sentences
why (without their input the site will look like every other site) and ask
for the minimum. Never fill a missing answer with an invention.

## Step 1 - the interview

Ask in **small batches** (2-4 questions at a time, not a form of 30), in plain
words, and accept any kind of answer: a voice note, a pasted bio, an old
site, a PDF, a folder, a rant. Pull the facts out yourself and ask only for
what is still missing. Use `brief_template.md` (next to this file) as the
checklist; you may skip questions the person has already answered.

The six blocks, all required (a block may be answered with "later" only
where marked):

**A. Who and what** - name, what they do, for whom, how long, the facts that
make them credible (licences, years, numbers, clients, media, awards, roles,
family if they want it shown), what makes them different from others in the
same job. Only facts they give you; never a number they did not say.

**B. Their words and tone** - ask them to talk freely: what they stand for,
what they never do, the sentences they repeat to clients, what clients say
about them, words they hate. Their phrases become the headlines (the best
headline on a site is usually something they already say). Ask what tone:
calm and expert, warm, bold, playful...

**C. Inspiration and art direction** - the most important block, and the
one that stops a generic site. No art direction from you alone, ever. Two
ways in, offer both:

*1) They bring it (best).* Send them to Pinterest with concrete searches
and ask for 10-20 saved images (a board link, screenshots or a folder):
- `web design <their field>` (e.g. "web design insurance", "web design lawyer"),
- `luxury website design`, `editorial website`, `<their field> branding`,
- the worlds they want to belong to: a hotel, a watch or fashion brand, an
  interior, a magazine they love ("Hermès", "Aman hotel", "old library").
Also welcome: screenshots of any site, photos of objects, colours, fabrics.
Not only websites - any visual world they want to belong to.

*2) You propose, they click (when they have nothing, or to sharpen it).*
Find 24-40 candidate images across 3-4 clearly different directions
(e.g. "emerald + gold quiet luxury", "warm minimal beige", "bold dark
editorial", "fresh light and green"), then let them choose in the picker:
- sources, use what this session has: **Pinterest** through an Apify actor
  (search the Apify store for a Pinterest search scraper, run it with the
  queries above, take the image URLs); a web search tool (Exa or other) for
  design galleries and brand sites; and/or **generated mood tiles** with the
  image tool (interior, materials, a page mock in each direction) - always
  possible once an image tool is connected. Never scrape anything that needs
  the person's login.
- write `candidates.json` (`[{id, url | path, direction, source, note}]`)
  and open the picker: `python3 $SKILLS/website/scripts/picker.py
  candidates.json --out picks.json --lang sr` (lang `en` for English). The
  person clicks once = like, twice = not for me, may add a comment per image,
  then "Send"; read `picks.json`.
- Read the likes AND the dislikes (what they reject is as useful), then do a
  second, narrower round inside the winning direction if it is not clear yet.

Look at every chosen image (Read them), then write back a short art
direction and get a yes:
- mood in one line (e.g. "emerald and gold quiet luxury, like an old hotel lobby"),
- palette of 5-7 colours with hex values, taken from the inspiration,
- two fonts: a display face for headlines and a text face (Google Fonts),
- the photo style (light, setting, wardrobe, colours in the frame),
- what the site must never look like.
If no tool can show images and they bring nothing, describe 3 contrasting
directions in words (with palettes) and let them pick - never decide alone.

**D. Images** - ask: do you have your own photos you want on the site?
- **Yes:** ask for them, check quality (sharp, big enough, consistent light),
  and use them. Generate only what is missing, if anything.
- **No / not enough:** the site needs generated scenes of the real person.
  That needs an image tool connected to Claude. Check this session's tools:
  ElevenLabs creative tools (`creative_*`) or fal (`mcp__fal__*` / a fal
  connector), or another image-edit model that takes reference images. If
  there is none, **stop and ask them to connect one** (claude.ai → Settings
  → Connectors → add fal or ElevenLabs, then start a new chat or reload
  tools) - do not build with stock photos or empty boxes instead. Then ask
  for **3-5 clear photos of the person** (face visible, different angles,
  natural light) as references, and agree the list of scenes from blocks A
  and B (see Step 3).

**E. Sign or logo** - do they have one (ask for the file)? If not, offer to
make one from their initials and the art direction (a sketch on a napkin is
a great start - ask for a photo of it). Optional: may be "later", then the
header uses their name set in the display font.

**F. The goal and the practical bits** - what should a visitor do (call,
book, write, buy, sign up)? Phone, email, address, social links, booking
link, form receiver. Domain bought or not, where it should live (Vercel by
default). Contact details may be "later", but then the site shows clearly
marked placeholders and you say so at the end - never invented numbers or
addresses.

When all six blocks are answered, write `brief.md` in the project folder
(the template's shape) and show the person a short summary: the art
direction, the section list with what goes in each, the image list. **Build
only after they say OK.** Changes later go into `brief.md` first.

## Step 2 - the structure

Make the sections from the content, not from a template: a section exists
only if the brief has real material for it. A typical personal/expert page:
header with sign and CTA, hero (their sentence + their best photo), a strip
of true facts, about, values or approach (their own words), services, media
or proof, team or community, contact, footer. Cut what has no material; add
what the person is special for (e.g. a section for a mediator, a portfolio
grid for a designer).

## Step 3 - the images (only after the brief is OK)

- One scene per section that needs a photo, and every scene tells something
  true from the brief (her with a client at a café, on site with a damaged
  car, in a TV studio...). Several poses: standing, sitting, close portrait,
  with people, in the field.
- Model: an image-EDIT model that takes the reference photos (e.g. fal
  `nano-banana` edit models via `recommend_model`, or ElevenLabs
  `gemini-nano-banana` with the references as asset nodes). 2K, jpeg.
- Start every prompt with an identity line, e.g. "The exact same woman as in
  the reference photos, same face, same body, same hair - do not slim,
  beautify or change her", then the scene, then the art direction (setting,
  palette, wardrobe, light, "editorial photography, natural skin").
- Send independent scenes in one batch; save every result to the project
  folder with a readable name (`01_hero_office.jpg`).
- **Look at every image** before using it: identity drift, extra people who
  look like the person, wrong-language or garbled text (signs, documents,
  screens), odd hands, charts or claims the person did not make. Redo or
  drop what fails, and tell the person what you dropped.
- For the site make web copies (long side ~1600 px, quality ~78, e.g.
  `sips -Z 1600 -s formatOptions 78`), keep the originals.
- A logo from a sketch: generate photoreal variants (e.g. a gold coin or a
  seal in the art direction), let the person pick, then make a flat frontal
  version on black and cut it to a transparent PNG/WebP for the header,
  favicon and any 3D use.

## Step 4 - the build

A static site is enough for a one-page home: `index.html` + `img/`, no
framework, no build step (easy to hand over and host anywhere). Use a
framework only if the person needs one.

- CSS variables from the art direction palette; the two fonts from the brief.
- Copy written from the person's words. Read every sentence against the
  brief: if a fact is not in the brief, it is not on the site. No invented
  testimonials, client counts, prices, awards or quotes. A quote is used only
  if the person said it (or approved it).
- Real HTML: `lang`, `<title>`, meta description, alt text on every image,
  real buttons and links, a form that says where it sends (or is marked as
  not connected yet).
- Motion with restraint: a soft reveal on scroll, gated so content is
  visible without JS (`.js .reveal{opacity:0}` and add the `js` class from
  the script); respect `prefers-reduced-motion`.
- One signature moment if the brief supports it (e.g. the sign as a 3D coin
  that turns while scrolling) - one, not five.
- Responsive: one column under ~980 px, check 375 px and 1440 px.

**Never (the slop list):**
- "Welcome to my website", "We help you grow", "elevate / unlock / empower",
  "Your trusted partner", lorem ipsum, filler paragraphs.
- Purple-blue gradients, glassmorphism blobs, emoji or generic line icons in
  three identical feature cards, a palette the person did not choose.
- Stock photos, or AI people who are not the person, as the main images.
- Invented numbers, reviews, logos of "clients", awards, phone numbers.
- Every section the same layout; centre-aligned everything; walls of
  bullet points.

## Step 5 - check

- Serve it locally (a static server, e.g. `python3 -m http.server`) and look
  at it: screenshots of the whole page on desktop (1440) and phone (375)
  - with headless Chrome or the browser pane. A tall headless screenshot
  makes `100vh` sections huge, so test with a fixed height override.
- No horizontal scroll on the phone; every image loads; no console errors.
- Read the page once as a visitor: is every sentence true and in their
  voice? Is the call to action obvious?
- Show the person the screenshots and list what is still missing (contact
  details, form receiver, domain).

## Step 6 - publish and hand over (only when asked)

- Publishing is the person's call: ask before you deploy. Vercel: in the site
  folder `vercel deploy --prod --yes`; give the link and check it returns
  200 for the page and the images.
- Handing over to someone else's Vercel: zip the folder (`index.html` +
  `img/`), plus a short instruction: Vercel → Add New → Project → upload the
  folder (Framework: Other) → Deploy; then Settings → Domains → add the
  domain; at the registrar an `A @ 76.76.21.21` and `CNAME www
  cname.vercel-dns.com` (or the values Vercel shows); keep MX records if the
  domain has e-mail. A domain can be on only one Vercel project at a time.
- Optional for a demo video: a full-screen "build visualizer" page that shows
  the site being assembled from its materials (photos, texts, palette, fonts,
  components flying into place) - offer it, do not make it unasked.

## Files next to this skill

- `brief_template.md` - the brief checklist and the shape of `brief.md`.
- `scripts/picker.py` - the inspiration picker (like / not for me per image,
  comments, result in `picks.json`).
