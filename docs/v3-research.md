# NOESIS v3 research (10 Dec 2026)

Why the system changed from 3-8 minute illustrated retellings to 12-30 minute sagas, and what was checked.

## KinoMakesSense (the reference)

Public numbers (vidIQ, 10 Dec 2026; Social Blade showed 20.8K subs / 1.63M views on 3 Oct 2026):

| | |
|---|---|
| Subscribers | ~35,700 (+3,700 in 28 days) |
| Total views | ~3.71M (~694K in the last 28 days) |
| Videos | 11 |
| First lore video | Jul 14, 2026 |
| Modeled ad revenue (vidIQ estimate, not real income) | ~$1,800 total |

Known videos and views:

| Date | Title | Views |
|---|---|---|
| Jul 14 2026 | How It All Started - The Complete Resident Evil Lore (Part 1) | 679K |
| Aug 7 2026 | The Las Plagas Saga - The Complete Resident Evil Lore (Part 2) | 218K |
| Aug 23 2026 | A Man Made a God - The Complete God of War Story (Part 1) | 1.73M |
| Sep 10 2026 | The End of Olympus Begins - The Complete God of War Story (Part 2) | 574K |
| Oct 27 2026 | The Man Who Built a Paradise in the Apocalypse (The Last of Us) | 200K |
| Nov 26 2026 | The Lost Years of Kratos (Part 3) | 165K |

What that shows:

1. **Format**: `<emotional hook phrase> - The Complete <World> Story (Part N)`. The hook phrase is about a person
   and a fate; the suffix promises completeness and order (people binge "complete" lore).
2. **Demand riding**: every video explains a world millions already care about because of a game. The God of War
   saga (Greek myth through a game) is the biggest hit.
3. **Part 1 wins**: Part 1 of each saga has about 3x the views of later parts. New series starts are the growth engine.
4. **Cadence**: about one long video a month, 25-35 minutes. Quality over quantity; the channel went from zero to
   35K subscribers in five months with 11 videos.
5. The older channel metadata ("Easy to Understand Complex Ideas") is the "makes sense" promise: untangling
   confusing lore in plain words. NOESIS adopts that as the narrator's job, not the wording.

Not yet checked (needs the home PC, YouTube is blocked in the cloud environment): exact durations, chapter lists,
and transcripts for a line-by-line study of hooks and re-hook timing. When done, add the findings here and to
`noesis-storyteller/references/longform.md`.

NOESIS translation: The Complete Greek Mythology Story, The Trojan War, The House of Atreus, The Complete Norse
Mythology Story, plus standalones. See `skills/noesis-showrunner/references/slate.md`.

## Voice: what sounds acted, for free

| Finding | Source |
|---|---|
| Gemini 3.8 Flash TTS is free on the Gemini API free tier, controllable per part with `speech_metadata.style`, supports designed voices (`POST /v1beta/voices`) | ai.google.dev speech-generation and voice-design docs |
| Free tier limit measured: **10 requests/day per TTS model** (429 `GenerateRequestsPerDayPerProjectPerModel-FreeTier`) | our test, 10 Dec 2026 |
| One request can hold many styled parts: a 57 s, 9-beat hook came back as one file | our test |
| Inline `<long pause>` was sometimes spoken aloud | our test (listening QA) |
| Gemini text models can listen and transcribe audio, giving QA and approximate timestamps | our test with gemini-3.5-flash |
| Pitch range (p10-p90): Gemini voices 8-15 semitones, Kokoro samples 6-10 | our measurement |
| Chatterbox Turbo (MIT, 350M, `[sigh]` tags) and Qwen3-TTS (Apache-2.0, VoiceDesign 1.7B, ~8 GB VRAM) are the local fallbacks; both need Hugging Face downloads | popularai.org, creativeaishow.com, model cards |
| DramaBox (Resemble) is archived and needs ~24 GB VRAM; IndexTTS is non-commercial | GitHub READMEs |

## Hook / retention tools (beyond the V2 list, audited in `repo-audit.md`)

| Repo | License | Use |
|---|---|---|
| AgriciDaniel/claude-youtube | MIT | 14 `/youtube` sub-skills (ideate, script, hook, metadata, analyze). Good for the publishing and analytics step; optional paid MCPs not needed |
| yaxeen/storytelling-skills | MIT | Long-form structure and retention audit: adapted into `noesis-storyteller` |

No tool makes a script engaging by itself. The gains come from structure (acts, loops, re-hooks every 60-90 s),
a narrator with a personality, characters who speak, and acted delivery. `script_lint.py` checks what can be
measured.
