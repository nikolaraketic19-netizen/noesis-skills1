---
name: noesis-showrunner
description: Use before any new NOESIS episode or series to choose which myth to tell, score whether it can carry 12-30 minutes, plan multi-part sagas ("The Complete ... Story, Part N"), write the series bible and the episode slate. Also use when asked "what should the next video be".
---

# NOESIS showrunner (what we make, and why it can hold 20 minutes)

A 20-minute video is not a long version of a 3-minute myth. It is a saga: several turning points, characters who
want things, a world that changes. Pick stories that already have that, or the episode will be padding read aloud.

Read `references/slate.md` for the current ranked slate and series plans before proposing anything new.

## The reference model (what we learned from lore channels)

- Lore channels that grow fast make **numbered sagas about worlds people already care about**: "<hook phrase> -
  The Complete <World> Story (Part N)". Part 1 usually gets the most views; later parts live on the binge.
- They **ride existing demand**: a game, film or show has made millions curious about a world, and the channel
  explains the whole story in order. For NOESIS that demand is Greek myth (God of War, Hades, Nolan's The Odyssey,
  Percy Jackson), Norse myth (God of War Ragnarok), Chinese myth (Black Myth: Wukong), Egyptian, Mesopotamian.
- **Quality over quantity**: about one long video a month at the start, each one the best we can make, plus Shorts
  cut from it.
- The format must stay ours: our art style, our narrator, and our angle ("what the oldest sources say versus what
  later writers invented"). Never copy another channel's scripts, titles word for word, art or voice.

## Step 1: score the myth (the 12-30 minute test)

Score 0-5 each; a saga part needs **>= 24/35** and no zero.

| Criterion | 5 looks like |
|---|---|
| Conflict engine | A protagonist and an antagonist who both want something and both act (not "a monster exists") |
| Turning points | >= 5 distinct reversals or escalations in the source material for one episode |
| Character change | Someone ends the episode different (worse is fine): a choice with a cost |
| Mystery / source gap | The oldest version differs from the famous one, or sources contradict: our NOESIS twist |
| Visual set pieces | >= 4 scenes that look spectacular in silhouette (a war, a descent, a transformation, a feast) |
| Search demand | A current game/film/show or a perennial question pulls viewers to it (name the source of demand) |
| Series hook | It ends on a door into the next part (a curse, a prophecy, a survivor, an unpaid debt) |

Myths that fail usually have one event and a moral (Narcissus, Arachne, Midas). Those become Shorts or a chapter
inside a saga, never a 20-minute episode.

## Step 2: plan the saga

For each series write `series/<slug>/bible.md`:

1. **Spine**: one sentence of the whole saga's conflict ("Every king of the gods fears his own son, and every one is
   right").
2. **Parts**: 3-6 parts of 15-25 min. Each part has its own protagonist goal, climax and cliffhanger; the series has a
   running question that only the last part answers.
3. **Cast sheet**: every recurring character with want, fear, signature silhouette (pose, prop, color accent) and a
   voice note (for character lines; see `noesis-voice` cast).
4. **Running loops**: prophecies, curses, objects, debts that cross episodes, with where each opens and closes.
5. **Recap rule**: Part N opens with its own hook, then a 20-40 s "previously" told as a story, never a list.
6. **Our twist per part**: the source gap that makes this part ours (e.g. "Hesiod has no Pandora's box, it was a jar;
   Erasmus made it a box in 1508").

## Step 3: package before writing

For each part: 5 title options in the series format, 3 thumbnail concepts (one figure, one moment, max 3 words),
the target viewer in one sentence, and where demand comes from. Hand off to `noesis-storyteller`.

## Step 4: the slate

Keep `references/slate.md` current: series in order, status per part, and the next 3 episodes. After each upload,
add real numbers only (from YouTube Studio) to `analytics/episodes.csv` and re-rank: a series whose Part 1 under-
performs gets one more part, not five.

## Rules

- Never pick a myth because it is short. Pick it because it has a fight in it.
- Living religions (Hindu epics, Bible stories, Norse revival faiths) get the same care as history: name the
  tradition accurately, no mockery, and say when a story is scripture to living people.
- Monetization: YouTube's July 2026 rules punish template-like mass content. Each part must contain its own sourced
  finding and its own conclusion; the series format is a container, not a template for the words.
