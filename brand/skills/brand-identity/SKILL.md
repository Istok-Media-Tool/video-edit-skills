---
name: brand-identity
description: Build the complete visual identity of a brand and write it into Istok Studio as an AI-ready brand book (Brand Context) - read what exists, find the one idea, propose 2-3 authentic graphic directions with real examples (never generic AI looks), then logo, symbol and seal, colour pairs, type, illustration world, photography, motion and applications, 6-10 finished post templates each with a layout an AI can rebuild (the page opens Claude or ChatGPT with a prompt for that exact post), rules with do / don't examples, voice. Also refreshes or rebrands an existing identity, with before / after. Use whenever someone wants a brand's look, e.g. "napravi vizuelni identitet", "napravi brend identitet", "napravi brand book", "knjiga standarda", "smisli izgled brenda", "boje i fontovi za brend", "napravi šablone objava", "ne sviđa mi se kako brend izgleda", "rebrending", "make a brand identity", "brand guidelines", "post templates". Runs AFTER brand-name when the brand has no name yet.
---

> `$SKILL` below is the folder of this skill (the base directory shown when the skill loads).

# BRAND IDENTITY - a brand book that an AI can work from

Talk to the person in their language (often Serbian), in plain words, one
question at a time. Prompts and notes for yourself are in English.

## What you are making

Not a PDF that is opened once. The result is the brand's page in Istok Studio
(**Brand Context**): a person looks at it and understands the brand, and an AI
reads it and makes a post that looks right. So every part has two halves:

- **a finished example** (a picture people judge in one second), and
- **the rule in numbers** (px, hex, font and weight, what is behind what).

An example without numbers can't be repeated. A number without an example can't
be judged. A part that has only one half is not finished.

**You propose, the person chooses.** Everything you made up is `proposed` until
they say yes in the chat; what they said themselves is `approved`. Never
invent facts: customers' sentences, prices, numbers, awards, dates, health
claims. Where a template needs one, write that the real one goes there.

**Save as you go.** Ask them to open the brand's page next to the chat, and
write each part into Studio as soon as it is settled, so they watch it grow and
nothing is lost if the talk stops. Next time, skip what is already there.

## 0. Read first

1. `list_brands`, then `get_brand_context` and `get_brand` from the
   `istok-studio` connector. No connector: say how to connect it, and work
   in a local folder until then.
2. Look at what the person has: site, Instagram, packaging, photos. Look with
   your eyes, at screenshots.
3. No name yet: run `brand-name` first. The logo and the idea need it.
4. Find out the kind of brand, because it decides which photos you ask for:

| Kind | Photos |
|---|---|
| Personal | their face, whole figure, the place they film in, what they wear |
| Product | the product from several sides, the pack, where and how it is used |
| Person behind a product | all of that, and the person working with the product |

**New look.** Open with exactly this question:

> Imaš li već neku ideju kako brend treba da izgleda, ili bar šta sigurno ne želiš? Ako nemaš, ja predlažem, a ti biraš.

An idea is saved and gets an honest opinion: what works, what is risky. It
stays one of the directions; at least one of yours always stands next to it.
Several ideas: say what is good and what is risky in each, and which fits best.
Come back to the idea once you know the customer: "At the start you said X. Now
that I know who buys, I think ...". Never just "great idea".

**Existing look they don't like.** Look first, then ask:

> Pogledao sam kako brend sada izgleda. Šta ti se tu ne sviđa, a šta bi da ostane?

Say what people already recognise and must stay, what works against the
customer, and whether it needs a refresh or a full rebrand. They decide. Show
every proposal as before / after. Keep the old identity in `notes` as
"prethodni identitet".

## 1. The core

Ask only what is missing: what it sells and for how much, what makes it
different, where people meet the brand most (shelf, feed, street), 2-3
competitors. A general answer ("we are quality") gets a request for one real case.

**Customers, 1-3 groups**: who they are, what bothers them, what they want, what
stops them from buying, and the words they use for it. People answer "who is
your ideal customer" badly, but they easily send a screenshot of a message,
comments, reviews, a voice note or old posts. Ask for that material first and
read the customer, their words and the real stories out of it.

Then find **the one idea**: a picture, a custom, an object or a movement that
belongs to this brand and that a competitor could not put on their page. Good
sources: where the thing comes from, what it does in the hand, a local story,
the sound of the name.

Test it on three questions before showing it:

- Can it be drawn without words?
- Does it give the brand its own words? (weather, for a brand about rain: "danas pada grmljavina")
- Does it give at least five different pictures, not one?

If not, look further. Everything below grows out of this idea: the shape of the
letters, the symbol, the characters, the names of colours, the regular series.

## 2. Inspiration

Three sources: pictures the person uploads, their Pinterest board or one pin
(through Apify, a few cents; without it, through the browser), or your own
search with words from the core and the customers. Put the pictures on one local
page where a click means like and a second click means no, then ask **why** for the
strongest few: colour, letters, light, or nerve. Say it back in one sentence.

A reference shows the direction. Never copy its logo, characters, layout or
sentences. A private document someone was shown (another company's brand book)
may teach you structure; never publish it, quote it or name its owner.

## 3. Two or three directions

Offer the 2-3 that fit out of the techniques below (or another real one), one
sentence each on why, and **show them on this brand's own things**: the same
post in each direction, side by side, with the real name.

| Direction | What makes it real |
|---|---|
| Cut paper and gouache | uneven hand-cut edges, flat colour, no outlines |
| Studio colour | one seamless colour, hard flash, one odd prop |
| Print shop | halftone, two inks, slightly off register |
| Scrapbook | torn photos, tape, real handwriting |
| Watercolour | paper grain, pigment that pools at the edge |
| Zagreb school cartoon | wobbly line, limited animation, a lot of empty space |

**Out, because everyone gets them from an AI**: purple-blue gradients, glossy 3D
blobs, smooth corporate characters, glass cards, glow, cream paper with an old
serif and a gold line, a stock photo with a colour over it.

The chosen direction is also the style of the graphics inside the videos.

## 4. The system

Build in this order; each step uses the one before. Show after every group, not
only at the end.

1. **Logo.** Draw it as vector paths (SVG, letters as outlines, `viewBox`, one
   colour), never with an image model. Hide one thing in it that people like to
   find. The first logo file is the one the page recolours, so upload that SVG
   first. A personal brand may have only the name set in a font. Show it in use
   (light, dark, on a photo, small), with its clear space and smallest width, and
   show 4-6 ways it must **not** be used (stretched, recoloured, shadow, outline,
   rotated, on a busy picture, retyped in another font).
2. **Symbol and seal** for small places: avatar, icon, lid, sticker. Check the
   symbol at 32 px.
3. **Colour in pairs.** Each pair is background + letters, one pair per picture.
   Two neutral colours for long texts. Then the ratio (60 background, 30
   picture, 10 letters). Run `python3 "$SKILL/scripts/brand_tools.py" contrast <hex> <hex>`:
   4.5 or more for small text, 3 for large. A pair that passes only for large
   letters is allowed; write down which colour small text gets there.
4. **Type.** One font with character for headlines, one calm font for the rest,
   both with the letters of the brand's languages (č ć š ž đ). Contrast comes
   from size and weight: thin and huge next to a heavy logo, or the reverse.
   Fixed sizes in px on a post 1080 wide, always the same: headline, number,
   copy, small (30 or more).
   **Contrast** has few tricks; pick the 2-3 this brand uses and show each on a
   post: a huge word next to a tiny one, thin next to heavy, italic serif next to a
   plain sans, one thing in the accent colour and the rest neutral, one thing
   alone in a lot of empty space.
5. **Illustration world**, if the direction has one: 3-5 characters who each
   have a job (one explains, one brings news, one tells the forecast), and one
   pattern. Fix the style in one ready prompt.
6. **Photography**: light, background, what people do, where the empty space
   for text is. One ready prompt.
7. **Motion**: how the logo arrives and leaves, in seconds, and its one sound.
8. **Icons**: one stroke, one patch of colour, the 6-10 this brand needs.
9. **In the world**: the 3-5 things this brand really has or will have (pack,
   bag, van, sign, stand). Print (billboard, lightbox, flyer, label) only when
   the brand needs it. Never a wall of mockups for show.

### Making pictures

- The picture is made by an image model (FAL). **Letters and logo are not**:
  they are set in HTML over the picture, in the brand's font, with the SVG.
  When a logo has to lie on a real object (van, bag, box), give the model the
  logo as a reference image and compare every letter with the original after.
- Say the cost before a round of pictures and generate in parallel.
- Give the brand's flat colour as an exact hex, check it with an eyedropper,
  and correct the background when it is off.
- For a personal brand, the photos are of the person who uploaded them, in
  their space, with their permission.

## 5. Videos

The way videos are cut is the same for every brand: the way the Istok skills do
it. Don't offer editing styles. What the brand decides is how they **look**:

- **the picture**: warm and filmic, clean and bright, or high contrast; daylight or lamps;
- **the place**, and what is always in the shot;
- **clothes and props**, in the brand's colours or neutral;
- **who is in it**: the face of the brand, or only hands and the product;
- **graphics**, in the direction chosen in step 3.

Show 2-3 looks on **their own photo** of the place or the face, side by side. "Warm,
filmic" means nothing to people; their own kitchen in three versions does.

Write 4-6 filming rules, each with a picture: what is in the hands, how the
video starts, how often the picture changes, how it ends. For a brand that already
films, take them from its best videos, not from your head.

Then make **3-4 frames of future videos** (9:16), with a caption and a graphic in
place. By default every frame is **this person in the place where they film**, made
from the photos they uploaded; other people only when the scene needs them.
A brand without a face: hands, the product and the place. No photo of the place
yet: ask for it, don't invent a studio. Save them as a chapter.

## 6. Post templates

6-10 kinds of posts this brand will really publish. Cover the three levels, so
there is a template for every kind of message:

- **minimal**: one sentence, no picture;
- **balanced**: picture and headline (new thing, mood, story, offer, a customer's words);
- **informational**: steps or facts, usually a carousel;
- plus a cover for a reel and **one regular series** nobody else could have.

For each: `id`, name, format, when to use it, **layout**, and what the person
must bring. The page puts two buttons next to it, Claude and ChatGPT, which
open a chat with a prompt for exactly that post, built from this layout and the
brand's rules.

**The layout is the prompt.** Test: could someone who has never seen the
picture rebuild it from the text? It has to say where each thing stands (px from
the edge), its size, font, weight and colour, what is in front of what, how many
words fit, and what stays empty. 350-900 characters, no adjectives. People
forget these, so check them: the size for a **longer** word than the one in the
example, line height, the exact shape and height of any curved edge, wording
that changes with the product, and which colour name is which hex.

Finish each example: HTML at the exact size, real text, then
`python3 "$SKILL/scripts/brand_tools.py" shot page.html out.png 1080 1350`.
Name the files `template--<id>.jpg` and `book--<name>.jpg`.

### On-screen text

- Break lines by hand, by meaning. No short word left alone at the end of a line.
- 9:16: everything important between y 260 and 1330 and x 150 and 930.
- Text only on a calm, one-colour area.
- Captions: no coloured letters, no ALL CAPS, no thick outline, no strong shadow.

## 7. Rules and voice

8-12 rules, each one sentence that can be checked by looking, with one do and
one don't example. "Be modern" is not a rule. "One pair of colours in one
picture" is. Always cover text over a picture and captions.

For the voice, write the same post in two tones, with the customers' own words,
and let them pick. Then the words the brand uses, the words it never uses, and
two sentences in its voice next to two that anyone could have written.

## 8. Look at it

Open every picture at full size, then all templates together, small, like a
profile grid. Fix before showing:

- diacritics cut off, text outside the safe area, text touching the subject;
- a logo that differs from the SVG; letters an image model drew;
- two templates that look the same; a picture that would suit any brand;
- small text under 30 px or under contrast 4.5.

Then the hard test: give one template's prompt from the page to a helper agent
with no other context, for **another** product than the one in the example, and
ask it what it had to guess. If the post comes back wrong, the layout text is wrong.
Fix the text, not the post.

Last, the proof that the page works: using only what is in the brand, write one
reel idea, its first two sentences and one post. If they could belong to any brand
in the field, say exactly what is missing ("this is general because I have no real
customer story") and ask for that one thing.

## 9. Write it into Studio

| What | Tool |
|---|---|
| idea, look, voice, words, languages | `update_brand` (Serbian and English) |
| colours and fonts; captions | `set_fonts_colors`, `set_subtitle_style` |
| customers' words, real stories, filming space, look of videos and graphics | `update_brand` (`customer_voice`, `stories`, `space`, `visual_style`) |
| logo with its use and mistakes, sizes, icons, filming rules | `set_identity` |
| templates and chapters (symbol, ratio, contrast, illustration, photography, frames of future videos, motion, applications) | `set_templates` |
| rules with examples | `set_rules` |
| products, customers, competitors | `add_product`, `set_showcase`, `add_link` |
| logo SVG, font files, photos of the face, place and product | `get_upload_link`, part logo / font / face / space / product |
| all pictures at once | one `get_upload_link`, part visuals, no tag: the file names carry it |

A variable font file has `[wght]` in its name. Write colours one per line,
`#HEX role`, with `background`, `text` and `accent` first.

At the end call `get_brand_context` and read it as a stranger would. Then give
the person the link to the page and ask which proposals they approve. What they
approve becomes `approved`, the rest stays `proposed`. Inspiration pictures belong
to other people: they never go into posts or onto the brand's page.
