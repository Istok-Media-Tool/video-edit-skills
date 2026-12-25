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

## 0. Read first

1. `list_brands`, then `get_brand_context` and `get_brand` from the
   `istok-studio` connector. No connector: say how to connect it, and work
   in a local folder until then.
2. Look at what the person has: site, Instagram, packaging, photos. Look with
   your eyes, at screenshots.
3. No name yet: run `brand-name` first. The logo and the idea need it.
4. Find out the kind of brand, because it decides which photos you need:
   **personal** (their face, the place they film in), **product** (the
   product, the pack, the hand that holds it), **person behind a product** (both).

**New look.** Open with exactly this question:

> Imaš li već neku ideju kako brend treba da izgleda, ili bar šta sigurno ne želiš? Ako nemaš, ja predlažem, a ti biraš.

An idea is saved and gets an honest opinion: what works, what is risky. It
stays one of the directions; at least one of yours always stands next to it.

**Existing look they don't like.** Look first, then ask:

> Pogledao sam kako brend sada izgleda. Šta ti se tu ne sviđa, a šta bi da ostane?

Say what people already recognise and must stay, what works against the
customer, and whether it needs a refresh or a full rebrand. They decide. Show
every proposal as before / after. Keep the old identity in `notes` as
"prethodni identitet".

## 1. The core

Ask only what is missing: what it sells, 1-3 groups of customers (who, and
what they want), where people meet the brand most (shelf, feed, street).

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

From the person (uploads, a Pinterest board through Apify) or your own search.
Show 6-9 real pictures and ask which ones pull them. Note **what** they liked:
colour, letters, light, or nerve. Say it back in one sentence.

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

A personal brand picks how the videos look (colour, light, place, graphics).
The way they are cut stays the way the Istok skills cut them.

## 4. The system

Build in this order; each step uses the one before. Show after every group, not
only at the end.

1. **Logo.** Draw it as vector paths (SVG, letters as outlines, `viewBox`, one
   colour), never with an image model. Hide one thing in it that people like to
   find. The first logo file is the one the page recolours, so upload that SVG
   first. A personal brand may have only the name set in a font.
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
   Sizes in px on a post 1080 wide: headline, number, copy, small (30 or more).
5. **Illustration world**, if the direction has one: 3-5 characters who each
   have a job (one explains, one brings news, one tells the forecast), and one
   pattern. Fix the style in one ready prompt.
6. **Photography**: light, background, what people do, where the empty space
   for text is. One ready prompt.
7. **Motion**: how the logo arrives and leaves, in seconds, and its one sound.
8. **Icons**: one stroke, one patch of colour, the 6-10 this brand needs.
9. **In the world**: the 3-5 things this brand really has or will have (pack,
   bag, van, sign, stand). Never a wall of mockups for show.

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

## 5. Post templates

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

## 6. Rules and voice

8-12 rules, each one sentence that can be checked by looking, with one do and
one don't example. "Be modern" is not a rule. "One pair of colours in one
picture" is. Add the words the brand uses, the words it never uses, and two
sentences in its voice next to two that anyone could have written.

## 7. Look at it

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

## 8. Write it into Studio

| What | Tool |
|---|---|
| idea, look, voice, words, languages | `update_brand` (Serbian and English) |
| colours and fonts; captions | `set_fonts_colors`, `set_subtitle_style` |
| logo, sizes, icons, filming | `set_identity` |
| templates and chapters (symbol, ratio, illustration, photography, motion, applications) | `set_templates` |
| rules with examples | `set_rules` |
| products, customers | `add_product`, `set_showcase` |
| logo SVG, font files | `get_upload_link`, part logo / font |
| all pictures at once | one `get_upload_link`, part visuals, no tag: the file names carry it |

A variable font file has `[wght]` in its name. Write colours one per line,
`#HEX role`, with `background`, `text` and `accent` first.

At the end call `get_brand_context` and read it as a stranger would. Then give
the person the link to the page and ask which proposals they approve. What they
approve becomes `approved`, the rest stays `proposed`.
