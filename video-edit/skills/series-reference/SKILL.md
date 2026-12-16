---
name: series-reference
description: Put ONE reference to a series people are watching right now (Netflix, HBO / Max) into a reel or lesson scenario - only where the scenario has room and the series gives a better metaphor than plain words, and only series that are really popular now (Netflix's own weekly Top 10, checked fresh every time; HBO / Max hits verified by search, never from memory). Finds the beat that needs it (an abstract idea, a twist, the lowest point of the attention curve), matches it with a moment of the series that people know even without watching it (the premise, the famous rule, the scene everyone memed), scores every candidate and says "no reference" when nothing is strong enough. Writes the line (spoken, short), the [REF:] tag and a visual that uses no footage, logos, stills or the show's music. Use when the user wants "referenca iz serije", "ubaci Netflix / HBO seriju u scenario", "pop kultura u reelu", "metafora iz serije", "nešto što ljudi sad gledaju", "kao u Squid Game", "aktuelna serija", "series reference", "pop culture reference"; the script skill also calls it as an optional pass after the first scenario.
---

> `$SKILLS` below is the folder that holds this skill's folder: the parent of the base directory shown when the skill loads (the plugin's `skills/` folder).


# SERIES REFERENCE - a series people watch right now, as a metaphor in the scenario

Talk to the person in their language (often Serbian). The scenario, tags and
any page stay in English (the reel's language), like the script skill.

## The idea

A reference to a series the viewer watched LAST WEEK is a free lift: the
viewer recognises something of their own in someone else's story, and an
abstract point gets a picture they already carry in their head ("it's
basically Squid Game, but for avocado farmers"). It works only when three
things are true at once:
1. **Everyone knows it now** - a hit of the last weeks, or a phenomenon
   people still quote. A show nobody watches is a joke that misses.
2. **It explains the point better** than the plain sentence would. If the
   line still works with the series name cut out, it is decoration - drop it.
3. **People get it without having watched** - the premise, the famous rule,
   the meme scene, the character everyone talks about. Never a plot detail.

**"No reference" is a normal, good result.** Never force one in; say why
there is none and what the closest candidate was.

## Step 1 - the scenario and its slots

Read the scenario (`<topic>_scenario.md`, made by the script skill) and, if
it exists, `<topic>_scenario.lifts.json`. Slots worth a reference, best
first:
- the **lowest stretch of the attention curve** (LOW / SLOW in script_check,
  or the biggest gap between big lifts) - a reference there lifts the bird;
- an **abstract idea** that has no object yet (a system, a rule, power,
  betrayal, a con, being underestimated, a game with stakes, a time limit,
  an outsider who wins, a family business, starting over);
- the **set-up of the twist** - the series names the belief the audience
  holds, the twist turns it.

Never: in place of the hook's object (the first 3 s stay the real object;
a reference may come as the second sentence), in the last line (the ending
pays off the prop and echoes the hook), or in a line that carries a fact
the reel depends on.

## Step 2 - the pool: what is watched NOW (fresh every time, never from memory)

**Netflix** - its own weekly Top 10, the official numbers:

```
python3 <this skill>/scripts/series_pool.py --weeks 12 --country US,GB
```
(`--country RS` for a Serbian reel; the audience's countries for others.)
It lists the TV titles of the last 12 weeks by views, weeks in the Top 10,
best rank, last week charted, and the all-time phenomena (Squid Game,
Wednesday, Stranger Things, Adolescence ...) with when each last charted.

**HBO / Max** has no public chart file, so search (WebSearch, run these in
one turn; "extended" if the standard results are thin or old):
- `most watched HBO Max series this week` / `HBO Max top 10 <month year>`
- `Nielsen streaming top 10 <latest week>` (US, covers Max and Netflix)
- `<series> viewers record HBO` for a candidate, to confirm the numbers
Take a show only with a number from a source dated in the last ~3 months
(viewers, a record, a Top 10 place). Never pull a famous HBO show from
memory without checking it is still talked about now.

**Who is in the pool:**
- **Now:** in the Netflix global Top 10 for **2+ of the last 12 weeks**, or
  an HBO / Max show with a recent ratings / record source; charted in the
  audience's countries (`[in US,GB]` column).
- **Phenomenon:** the all-time list or a show that had a cultural moment
  (memes, news, a new season) - still fine if it charted in the last
  ~18 months, or a new season is coming / just came.
- **Drop:** kids shows, docuseries and true crime about real victims,
  stand-up, reality / dating shows (unless the metaphor is exactly about
  that format), anything political or about a real tragedy.

## Step 3 - match slots with series

For each slot, find series whose **widely known element** says the same
thing as the beat. Research each candidate briefly (WebSearch) so the
element is described correctly - the premise, the known rule, the scene
from the trailer / the memes, a well-known character trait. Write it in
one line: `slot -> series: element -> the point it makes`.

Score every candidate 0-5 on each:
| | what it means |
|---|---|
| **Fit** | the metaphor explains the point better than the plain line |
| **Known** | people who never watched it still get it (premise / meme level) |
| **Fresh** | watched now (Top 10 weeks, recent ratings) or a living phenomenon |
| **Short** | says it in <= 12 spoken words, no set-up needed |
| **Visual** | can be shown with a real thing (Step 4), not footage |
| **Safe** | no spoiler beyond the premise, no tragedy, no mockery of real people, fits the brand |

**Use it only if Fit >= 4, Known >= 4, Safe = 5 and the total >= 24 / 30.**
At most **one** reference per reel (two only in a long lesson, far apart,
never the same series twice). If none passes: "no reference", with the best
near-miss and why it misses.

## Step 4 - write it in

- **The line:** spoken like a friend, not a quiz: "It's basically Squid Game -
  except the prize was a fruit." / "Think Wednesday Addams, but it's a
  bank." Present tense, the series name early, <= 12 words. It replaces a
  weaker sentence where it can - the reel should not get longer.
- **The tag:** `[REF: <Series> (<Netflix|HBO>, <season / year>) - <element> -> <point> m=0.45]`.
  script_check counts it as a story microhook (default strength 0.45 -
  between a number and an open question; give `m=` higher only when it is
  also the twist set-up).
- **The visual (real, no footage):** a printed news headline about the
  show's record held into the camera; the person's own TV / laptop with the
  title page for a moment (no episode footage); a prop that evokes the
  premise without copying a design (a numbered card, a red envelope, a
  chess piece, a black umbrella); or a watercolour graphic in the house
  style (akvarel-stil) that hints at the genre - never a character's
  likeness, a logo, a poster, a still, a clip or the theme music.
- Say the series' name - that is fine. Don't build the whole reel on it,
  and don't imply the show endorses anything.

Save as a NEW version (`<topic>_scenario_v<N+1>.md`, never overwrite), re-run
`python3 $SKILLS/script/scripts/script_check.py <file>` and compare
the lowest attention and the SLOW / LOW warnings before and after.

## Step 5 - report

In the person's language, short:
- the pool you used (source and week: "Netflix Top 10 to 29 Nov 2026",
  the HBO sources with dates);
- the top 3 candidates in a table (slot, series, element, line, score) and
  which one went in - or "no reference" and why;
- where it sits (time, the beat), the visual, what changed in the attention
  check;
- what to check before posting: a new season or big news on that show this
  week can make it fresher - or stale. The pool goes old in ~4 weeks;
  re-run Step 2 if the reel is shot later.

## Rules

- Popularity comes from data dated in the last ~3 months, never from memory.
- No spoilers past the premise / first episode; if the known element is a
  later twist, leave it.
- No footage, stills, posters, logos, character likenesses or theme music in
  the reel; the name and a short description are enough.
- Don't use it to mock real people, crimes or tragedies.
- One reference that lands beats three that wink.

## Example

`examples/avocado_with_ref.md` - the avocado scenario with one reference
(test, 7 Dec 2026; pool: Netflix Top 10 to 29 Nov 2026, Lupin #1 among
non-English TV, 54M views in 12 weeks, in the GB Top 10). The farmers who cloned the
patented tree become "a heist straight out of Lupin, in broad daylight,
with garden shears" - right before the $4,000 twist; Fit 4, Known 4,
Fresh 5, Short 4, Visual 4 (the grafting knife held up), Safe 5 = 26.
