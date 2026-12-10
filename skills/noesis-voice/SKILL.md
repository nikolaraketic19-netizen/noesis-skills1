---
name: noesis-voice
description: Use to cast, direct, generate and check the NOESIS narrator and character voices. Primary engine is Gemini TTS (free API tier, acting direction per beat, designed voices); local Chatterbox/Qwen3-TTS on the home PC as fallback. Covers the voice cast, per-beat direction, quota-aware rendering, listening QA and building narration.wav.
---

# NOESIS voice (acted, not read)

Flat narration comes from one pass at one intensity, written sentences, and nobody else speaking. Fix all three:
the storyteller writes for the ear, this skill directs every beat like an actor, and characters get their own voices.

## Engine choice (tested 10 Dec 2026)

| Engine | Cost | Acting control | Where it runs | Verdict |
|---|---|---|---|---|
| **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`) | Free tier: **10 requests/day per model** | `speech_metadata.style` per part, CAPS emphasis, designed voices | Cloud (API key) | **Primary** |
| Gemini 3.8 Flash-Lite TTS (`gemini-3.8-flash-lite-tts`) | Free tier, own 10/day quota | Same; supports designed voices | Cloud | Second quota pool, slightly less nuanced |
| Kokoro-82M | Free, local | Speed only | Anywhere, CPU | Old baseline; cannot act |
| Chatterbox Turbo (MIT) | Free, local | `[sigh]`, `[laugh]` tags, exaggeration | Home PC, GPU | Fallback if Gemini quota is not enough |
| Qwen3-TTS VoiceDesign (Apache-2.0) | Free, local | Instruction per line | Home PC, CUDA GPU ~8 GB | Fallback |
| ElevenLabs v3 / Gemini paid tier | Paid | Best | Cloud | Gemini paid is ~$0.8-1.6 per hour of audio if ever needed |

Do not use IndexTTS (non-commercial license) or DramaBox (archived, needs ~24 GB VRAM).
All Gemini audio carries an inaudible SynthID watermark; disclose AI voice in YouTube's altered-content setting.

## The cast (Gemini designed voices, stored in the user's Google project)

`voice/cast.json` holds the voice ids. Create new ones with POST `/v1beta/voices` (`type: prompted`, one or two
sentences on permanent traits only: age, timbre, texture, accent). Emotion goes in per-beat style, never in the
voice description.

| Role | Description used | Notes |
|---|---|---|
| NARRATOR (`noesis_narrator_a`) | Naturally expressive male storyteller, early thirties, warm, slightly textured mid-low voice, neutral American accent; intelligent, curious, intimate, like a friend revealing a forgotten story | Ranked best of three in the listening test |
| Gods (male) | e.g. Kronos: ancient, enormous god, very deep, slow, cold, gravelly, quiet menace | One designed voice per recurring character |
| Goddesses / women | e.g. Rhea: mature woman, warm low breathy voice, grief and fierce protectiveness | |

Keep the narrator identical across every episode. New characters get new voices; recurring ones reuse theirs.

## Directing each beat

Beats come from `script.md` as `[emotion | pace | volume]`. `gemini_tts.py` turns that into a short style string
("dread, drawing it out, slowly, quietly"). Rules:

- Style strings stay short and concrete: an emotion plus one delivery note. Long director's notes make the voice drift.
- Emphasis: CAPITALIZE one word per sentence at most ("five HUNDRED years").
- **Never put pause tags like `<long pause>` in the text**: in testing the model sometimes spoke them aloud. Use
  "..." for short pauses; long pauses are inserted as real silence between runs in the build.
- Character lines are short (under 20 words) and rendered separately with their own voice.

## Rendering within the free quota

10 requests/day per model means: **one request per run** (consecutive beats of one speaker, up to ~450 words,
each beat its own styled part). A 20-minute episode is about 8-10 narrator runs plus one per character line, so
budget 2 days of quota (or split across the 3.8 and 3.8-lite pools).

```
export GEMINI_API_KEY=...        # from aistudio.google.com/apikey; never commit it
python scripts/gemini_tts.py episodes/<slug>/script.md --cast voice/cast.json --out episodes/<slug>/vo
python scripts/gemini_tts.py ... --only b001-b040        # render a chapter
python scripts/gemini_tts.py ... --mode beat --takes 2    # per-beat takes (only when quota allows)
```

Finished runs are cached as files; rerunning skips them, so a quota stop just resumes tomorrow.

## Listening QA (you cannot hear; Gemini can)

`scripts/listen_qa.py` sends audio to a Gemini text model (separate, larger quota):

1. Transcribe each run; any missing, repeated or extra word (including spoken tags) fails the run.
2. Get approximate timestamps for cut points; snap to the nearest silence found by measurement.
3. Ask for a ranked judgment of takes ("acted vs read, 1-10, three weakest moments"). Treat as a second opinion.
4. Measure: loudness, clipping, pitch range in semitones (expressive narration is roughly 10+ st p10-p90; Kokoro
   measured 6-10).
5. Human ears on hero lines (hook, sag-point twist, climax, last line) before the full render.

## Build

`narration.wav` = runs and character lines in order with written pauses; 80 Hz high-pass; each run loudness-matched
to -16 LUFS before the mix; never speed a run up more than 8% (rewrite instead). Word timings for sync and captions
come from WhisperX on the home PC, or from `listen_qa.py` timestamps for rough cuts.

Adapted in part from MIT-licensed salomonMuriel/media-production-skills (voice-direction). See THIRD_PARTY_NOTICES.md.
