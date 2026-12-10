---
name: noesis-critic
description: Use to score a NOESIS script or cut against the 100-point rubric (pass at 85) before any final render or upload, with evidence for every score and a ranked list of fixes. Run it as an independent reviewer, not as the script's author.
---

# NOESIS critic

An internal quality gate, not a virality prediction. Be the harshest honest reviewer in the room.

## How to judge

1. **Independence.** Judge as if someone else wrote it. Get a second opinion from a different model with
   `scripts/gemini_critic.py` (free Gemini tier), and read both critiques before revising.
2. **Evidence or zero.** Every score cites the line, beat or timestamp it is based on. No evidence, no points.
3. **Read it aloud in your head at speaking pace** (about 150 words per minute) and note where attention would drift.
4. **Score each criterion with the anchors below**, sum, then apply the hard fails.
5. **Fixes, ranked by points recoverable.** Each fix names the beat and proposes concrete new text or a new shot.
6. Never inflate to pass. Scores of 95+ should be rare. If three rounds stay under 85, stop and ask the human.

## Rubric (100)

| Criterion | Max | 0-40% looks like | 80-100% looks like |
|---|---|---|---|
| Opening hook (first 30 s; verbal + visual + sound) | 20 | Starts with context, names, dates; picture static | Conflict in the first line; first frame confirms the title; sound design makes the moment land |
| Curiosity and mystery | 15 | Loops absent or closed immediately | Bookend loop plus a chain of loops; source twist withheld until the sag point |
| Emotional dynamics | 15 | One intensity throughout | Clear valleys and peaks; silence used; voice direction changes with events |
| Visual storytelling | 15 | Zooms on still images; events only told | Key events visible in order (the turn, the vanishing); motion motivated by story |
| Pacing and rhythm | 10 | Even pacing; filler; long exposition blocks | Re-hook every 30-60 s; dense and breathing sections alternate; nothing to cut |
| Narrative payoff | 10 | Ending fizzles or just stops | Opening loop closed explicitly; bookend; meaning earned |
| Originality | 10 | Generic retelling any channel could make | The episode's own sourced finding and conclusion; NOESIS voice |
| Ending and engagement | 5 | Multiple CTAs or bait | One real question or next-episode tease, under 15 s |

**Long-form checks (12-30 min)** that feed the scores above:
- Pacing: `script_lint.py` reports no re-hook gap over 120 s and 4+ re-hooks in the first 2 minutes.
- Curiosity: every chapter ends on a forward-pointing line; the sag point (40-60%) holds the biggest twist.
- Emotional dynamics: a breather follows every peak; the narrator reacts (about one aside per minute) and 3-6
  character lines are heard, not described.
- Visual storytelling: the visual mode changes at least every 2-3 minutes (animated scene, map, family tree,
  museum object, chapter card); no single mode runs over 4 minutes.
- Originality: the episode's own source twist is stated, sourced, and different from the series' other parts.

**Hard fails** (episode fails regardless of score):
- A factual claim with no ledger entry, or a dramatized detail stated as historical fact.
- Any banned AI phrase pattern from the storyteller skill left in the voiced script.
- The title's promise is not delivered.
- A saga part that does not end on a door into the next part, or a standalone with no closed bookend loop.
- (Cut mode) a technical QA failure from the editor or sound skill.

## Output: `critique_script.md` or `critique_cut.md`

```
SCORE: 78/100  (PASS >= 85)  HARD FAILS: none
| Criterion | Score | Evidence |
...
TOP FIXES (points recoverable)
1. [+6] Hook: beat 1 opens with "Orpheus was a musician..." Move beat 4 ("He had one rule") to 0:00 ...
2. ...
WHAT WORKS (keep): ...
```

## Cut mode extras

On a draft render, also check: first frame matches thumbnail promise; no static hold over 6 s without motion or a
new sound; every chapter card on time; caption errors; audio mix report attached and passing.

## Learning loop

After publishing, append to `analytics/episodes.csv` only real numbers from YouTube Studio (views, average view
duration, average % viewed, 30 s retention, retention at the sag point, subs gained, comments) plus the hook type,
critic score and voice engine. Never fabricate analytics. After 5+ episodes, compare critic scores with real
retention and adjust the weights in this file, noting the change and the date.
