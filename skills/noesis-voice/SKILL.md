---
name: noesis-voice
description: Use to cast, direct, generate and check the NOESIS narrator voice with free local TTS (Kokoro now; Qwen3-TTS and Chatterbox as upgrades), beat by beat with emotion, pace, pauses and multiple takes, then measure every take and build loudness-matched narration with word timings.
---

# NOESIS voice direction

The current narration sounds flat because one pass reads everything at one intensity. Direct it like an actor:
per beat, with intention, and with takes.

## The NOESIS narrator (identity, keep it stable)

Male, early thirties, warm, slightly textured mid-low voice. A storyteller revealing a forgotten story to a friend:
curious, intelligent, emotionally present. Moves between curiosity, excitement, suspense, disbelief and quiet
reflection. Varied pace, real pauses, subtle breaths. **Not** trailer bass, not monotone audiobook, not hype-reel.

Qwen3-TTS voice-design prompt (VoiceDesign model):
> A naturally expressive male storyteller in his early thirties, with a warm, slightly textured mid-low voice.
> Intelligent, curious, intimate and emotionally present. He speaks as if revealing a fascinating forgotten story to
> a close friend, moving between curiosity, excitement, suspense, disbelief and quiet reflection. Varied pacing,
> intentional pauses, subtle breaths, meaningful emphasis. No robotic rhythm, no trailer-style bass, no overacting.

Once a voice is chosen, save a 10-20 s reference clip and the exact engine settings in `voice/voice.json`
and reuse them for every episode (clone from that clip where the engine supports it).

## Engines (licenses checked Dec 2026; recheck model cards before commercial use)

| Engine | License | Emotion control | Notes |
|---|---|---|---|
| Kokoro-82M | Apache-2.0 | speed only, per chunk | Current. CPU fine. `am_fenrir`, `am_michael`, `bm_george` |
| Qwen3-TTS | Apache-2.0 | natural-language instruction per line | First upgrade. GPU strongly preferred; HF download |
| Chatterbox (Resemble) | MIT | `exaggeration`, `cfg_weight` | Second upgrade. Clone from reference clip. Output is watermarked (Perth) |
| IndexTTS-2 | bilibili license, non-commercial terms | emotion vector | **Do not use** for a monetized channel unless the license changes |
| ElevenLabs v3 | paid plan for commercial | audio tags | Quality reference only; Starter is $6/mo if ever needed |

## Workflow

1. **Split by beat** from `beats.json`. One file per beat: `vo/takes/b07_a.wav`, `b07_b.wav`.
2. **Direct each beat**:
   - Qwen3-TTS: the `instruct` string per beat, e.g. "quiet, slow, holding back fear; slight pause before 'right'".
   - Chatterbox: calm narration `exaggeration 0.35-0.5, cfg_weight 0.5`; peaks `0.7-0.9` with `cfg_weight 0.3`
     (lower cfg slows delivery). Never above 1.0 for narration.
   - Kokoro: pace via `speed` (0.85 tension, 1.0 base, 1.1 excitement), punctuation, and splitting a line into
     shorter chunks with inserted silence; it cannot act, so lean on script rhythm and the mix.
   - Pauses are inserted as real silence in the build step (`pause_after_s` from beats.json), not via dashes.
3. **Takes**: 2 per beat, 3-4 for hero lines (the hook, the turn, the payoff, the final line). Log seed and settings
   to `<take>.json`.
4. **Measure every take** (you cannot hear; measurements decide, ears confirm):
   - duration within +-25% of 150 wpm estimate for the line (else it rushed or dragged)
   - loudness of the raw take -16 to -24 LUFS; no clipping (true peak < -1 dBTP)
   - noise floor in pauses <= -60 dB
   - speech-to-text (faster-whisper / WhisperX) matches the text; a missed or repeated word fails the take
5. **Human ears** on hero lines only: export `review/hero_<beat>_<take>.wav` and ask.
6. **Build** `vo/narration.wav`: picked takes, 80 Hz high-pass, trim, loudness-match each line to -16 LUFS, insert
   pauses, never speed a line up more than 8% (rewrite the line instead). Write `vo/words.json` (word timings from
   WhisperX alignment) for captions and sound sync.

## Benchmark task (once, when a new engine is installed)

Same 20 s script (the hook + one tension beat + one quiet beat) through each available engine, exported separately
as `voice-bench/<engine>_<voice>.wav`, loudness-matched, plus a blind lettered copy for the human to rank.

Adapted in part from MIT-licensed salomonMuriel/media-production-skills (voice-direction). See THIRD_PARTY_NOTICES.md.
