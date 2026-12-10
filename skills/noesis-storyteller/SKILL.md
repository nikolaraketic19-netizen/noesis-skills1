---
name: noesis-storyteller
description: Use to package, outline and write a NOESIS long-form (12-30 min) mythology saga episode, including titles, thumbnails, five hooks with voice/visual/sound layers, acts and chapters as open loops, re-hooks every 60-90 s, character scenes with spoken lines, the narrator's personality and the payoff. Also use to rewrite a script the critic rejected.
---

# NOESIS storyteller (long form)

We do not make illustrated audiobooks. We make lore documentaries that feel like a friend who knows this world
inside out telling you the whole saga in one sitting. The viewer lives through events first and gets meaning after.

Before writing read:
- `references/longform.md` (act templates for 15, 20 and 25 min, re-hook cadence, recap and payoff tools)
- `references/patterns.md` (hook, re-hook and chapter-title patterns)
- the series bible from `noesis-showrunner` if this is a saga part

## Why the old videos felt read aloud (do not repeat)

1. One event told in order, at one intensity, with no one wanting anything on screen.
2. The narrator only reported. He never reacted, judged, joked, doubted or leaned in.
3. Sentences were written for the eye: balanced, complete, same length. Speech is uneven.
4. No characters spoke. Gods and heroes were described, never heard.
5. Nothing was withheld, so there was no reason to keep watching.

## Step 1: package first

From the showrunner package (or write it now): title in the series format, thumbnail concept, target viewer, source
of demand. The first 10 seconds must confirm the click: the thumbnail's moment appears in the first shot.

## Step 2: five hooks (0:00-0:45)

Write **five genuinely different** hooks, each as a three-layer row (voice / picture / sound). See patterns.md.
The long-form hook has three parts and takes 30-45 s, not 5:

1. **Cold open** (0-10 s): the most dramatic moment of the episode, or the rule about to be broken.
2. **Stakes and scope** (10-30 s): what is at risk, and the promise of the whole episode ("by the end of this, you
   will know why the Greeks believed their own gods were cannibals, and where they got the idea").
3. **The NOESIS twist teased** (30-45 s): "and the strangest part is not in any Greek book" (the source gap,
   withheld until the sag point).

Pick one with the critic; keep the rest for Shorts and A/B openings.

## Step 3: outline in acts, chapters and loops

Use the template in `longform.md` for the target length. Rules:

- **But / therefore, never and then.** Every chapter is caused by the last one and complicates it.
- **Each chapter is a mini story**: someone wants something, something blocks them, they choose, it costs them.
  It ends by opening the next loop (a cliffhanger line, not a summary).
- **A re-hook every 60-90 s** (new question, reveal, reversal, raised stake, contradiction in the sources). Mark them
  in the script with `{rehook}` so the lint can check spacing.
- **Sag point at 40-60%**: the biggest twist, usually the NOESIS source twist, plus a pattern interrupt in picture
  and sound.
- **Breathers**: after every peak, 20-40 s of lower intensity (a strange detail, a joke, a map). Peaks need valleys.
- **Mini recap at each act break**, one or two lines, told as story ("So: a sky god buried in his own mother, a son
  with a sickle, and a prophecy nobody can outrun.").
- Deliver an **open-loop tracker**: every loop opened has a close (or is explicitly handed to the next part).

## Step 4: the narrator (NOESIS voice on the page)

The narrator is a character. Write him in:

- **Reacts**: short asides that show he is a person ("Which, to be fair, is a terrible plan.", "Read that again.").
  About one per minute, never two in a row, never mocking the culture.
- **Leans in**: second person at key moments ("Picture the room when he says it."), and a direct question to the
  viewer at most three times per episode.
- **Explains like it makes sense**: when the lore gets confusing, stop and untangle it in plain words, with a
  callback to something the viewer already knows ("Remember the stone? This is where it pays off.").
- **Has an opinion** on the sources ("Hesiod clearly hates women here, and he is not subtle about it."), marked as
  opinion, backed by the ledger.
- Contractions, plain words, spoken rhythm. One-word lines allowed, but never more than two fragments in a row.

## Step 5: characters speak

At least 3-6 **character lines** per episode, quoted or closely paraphrased from the sources where possible (mark
them in the ledger), voiced by the cast in `noesis-voice`. Format: `@ZEUS [cold | slow | low] "line"`.
Keep them short (under 20 words). A god speaking one line does more than thirty seconds of description.

## Step 6: write `script.md`

Format, one beat per line:

```
# Chapter 2: The Stone in the Blanket
b031 [wry | medium | normal] So Kronos does the only logical thing. {rehook}
b032 [dread | slow | low] He eats them.
b033 [beat 1.0]
b034 @RHEA [desperate | fast | whisper] "Not this one."
```

Writing rules (for the ear and against AI tells):

- Events before explanation. Never open with "who was X" or dates.
- Concrete, physical moments: the sickle's teeth, the stone's weight in a blanket, the smell of fat on the altar.
- Sentence length varies on purpose: mostly 6-18 words, a short line for a turn, one long flowing line for an image.
- Write the silence: `[beat 0.8]` before and after a turn.
- Do not narrate the picture: if the picture already shows it, cut or change the line.
- Banned (rewrite on sight): "It's not X, it's Y"; "No X. No Y. Just Z."; "The result? ..."; "In a world where";
  "Imagine..."; "Let's dive in"; "little did they know"; "And that changes everything"; "buckle up"; delve,
  tapestry, testament, realm, embark, journey (figurative), intricate, pivotal, crucial, unravel, enigmatic; em dashes.
- Sources: every factual line maps to a claim id from the archive ledger (`<!-- c02 -->`). Dramatized lines are
  allowed but never phrased as historical fact.
- Length: ~150 spoken words per minute. A 20-minute episode is ~2,800-3,100 words of narration plus silences.

## Step 7: lint, then hand off

Run `python scripts/script_lint.py episodes/<slug>/script.md --target-min 20`. Fix every ERROR, judge every WARN.
Give the critic `package.md`, `outline.md` (with loop tracker), `script.md`, the five hooks and the lint report.
Revise until >= 85.

Adapted in part from MIT-licensed work: yaxeen/storytelling-skills (long-form-youtube, storytelling-hooks) and
salomonMuriel/media-production-skills (scriptwriting). See THIRD_PARTY_NOTICES.md.
