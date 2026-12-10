---
name: noesis-pipeline
description: Use at the start of any NOESIS episode or when unsure which NOESIS skill comes next. Routes long-form (12-30 min) animated mythology saga work through showrunner, archive, storyteller, critic, director, voice, sound, editor, and the final critic gate.
---

# NOESIS pipeline (router)

NOESIS is "the lore of humanity": long-form (12-30 min, default 20) animated sagas about myths, religions and old
ideas, released as numbered series ("<hook> - The Complete Greek Mythology Story (Part N)"), told as stories with conflict, drawn in a Greek-vase silhouette style (cairo renderer), narrated by an AI voice.
The channel angle: **what the oldest sources say vs what later writers invented.** That angle is also what keeps
every episode original under YouTube's July 2026 inauthentic-content rules: each episode must carry its own sourced
findings and conclusion, never a re-skinned template.

## Order of work (do not skip gates)

| # | Skill | Output file (in `episodes/<slug>/`) | Gate |
|---|---|---|---|
| 0 | `noesis-showrunner` | `series/<slug>/bible.md`, package | Myth scores >= 24/35; series cliffhanger defined |
| 1 | `noesis-archive` | `sources.md` (claims ledger) | Every story beat traceable to a source or marked *dramatized* |
| 2 | `noesis-storyteller` | `package.md` (title + thumbnail), `outline.md`, `script.md` | 5 hooks written, loop tracker complete, `script_lint.py` has no ERROR |
| 3 | `noesis-critic` (script mode) | `critique_script.md` | **>= 85/100**, no hard fail. Else back to 2 (max 3 rounds, then ask the human) |
| 4 | `noesis-director` | `beats.json` (emotion, shot, motion, sound per beat) | Every key event visible on screen |
| 5 | `noesis-voice` | `vo/` takes + `vo/picks.json` + word timings | Takes pass QA; human ears on hero lines |
| 6 | `noesis-sound` | `audio/stems/*.wav`, `audio/mix.wav`, `licenses.csv` | -14 LUFS, <= -1 dBTP, every event cued |
| 7 | `noesis-editor` | `render/draft_720p.mp4` then `render/final.mp4` | Technical QA passes |
| 8 | `noesis-critic` (cut mode) | `critique_cut.md` | >= 85/100 on the actual cut before upload |

Rules that hold across all steps:

1. **Show a human before spending big.** Before a full render, deliver three 10-15 s openings and the voice takes of
   the hero lines for review. Only render the full episode after approval.
2. **Never fabricate.** No invented quotes, sources, dates, view counts or analytics. Dramatized details are allowed
   in the telling, but the claims ledger marks them, and the script never presents them as fact.
3. **Preserve working files.** New versions get new filenames (`_v2`, `_v3`); never overwrite an approved asset.
4. **One episode folder holds everything** needed to re-render it: script, beats, takes, cues, licenses.
5. Keep the person's time in mind: report results in short, plain messages with the file to look at.

## Existing assets (home PC `D:\CLAUDE\noesis-pilot`, cloud copy in project files `noesis/ep01/`)

- `source/vase.py` cairo vase-silhouette renderer (figures, poses, walk cycles, portal light, shades)
- `source/episode.py` scene builder, `source/mix.py` synthetic drone/hit bed (to be replaced by `noesis-sound`)
- Voice: Gemini 3.8 Flash TTS with designed voices (`templates/cast.json`), free tier ~10 requests/day/model;
  Kokoro is retired except for drafts. See `noesis-voice`.
- Samples of the new format: project files `noesis/v3/samples/`.
