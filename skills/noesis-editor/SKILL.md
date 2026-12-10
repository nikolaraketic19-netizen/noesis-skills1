---
name: noesis-editor
description: Use to assemble and render a NOESIS episode from beats.json, narration and the audio mix using the cairo vase-silhouette renderer and FFmpeg (Remotion optional), with word-timed sync, chapter cards, captions, a 720p review render, technical QA and the final 1080p export.
---

# NOESIS editor

Turns the plan into a film. Keep the existing Python/cairo renderer; extend it rather than rewrite it.

## Timing comes from the voice

1. Get word timings for `vo/narration.wav` with WhisperX (forced alignment) or faster-whisper `word_timestamps=True`
   into `vo/words.json`. Beat start/end = first/last word of the beat's line, plus `pause_after_s`.
2. Scene functions in `episode.py` take `(ctx, t, d)` where `d` is that beat's duration; actions inside a scene are
   placed on fractions of `d` computed from word times (e.g. Orpheus turns at the word "turned").
3. Render frames at 24 fps (cinematic) to a frames folder per chapter, so one chapter can be re-rendered alone.

## Picture rules

- No shot over ~6 s without new motion, a new layer, a cut or a new sound (pattern interrupt).
- Camera moves are slow eases (ease-in-out, 2-6% scale per shot), never constant linear zooms.
- Parallax: draw bg, mid, fg as separate groups with their own offsets from `beats.json` layers.
- Transitions: hard cut by default; dissolve for time passing; fade to black only between chapters; a smash cut from
  loud to silent before the episode's key line.
- Chapter cards: 2-3 s, chapter number + curiosity-gap title, consistent typography, music change underneath.
- Captions for YouTube are uploaded as an SRT built from `words.json` (not burned in). Shorts get burned-in captions,
  short lines, lower third.
- Missing poses or effects listed in `renderer_todo` get built in `vase.py` (new pose dicts, new particle layers),
  not faked with zoom.

## Render ladder

1. Openings review: three 10-15 s openings, 1080p, each with its own mix. Wait for approval.
2. Draft: full episode at 720p, `-crf 28 -preset veryfast`, for the cut-mode critic and the human.
3. Final: 1080p (or 1440p for better YouTube bitrate), H.264 `-crf 18 -preset slow -pix_fmt yuv420p`,
   AAC 320k 48 kHz from `audio/mix.wav`, `-movflags +faststart`.

```
ffmpeg -framerate 24 -i frames/%06d.png -i audio/mix.wav -c:v libx264 -crf 18 -preset slow \
  -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart render/final.mp4
```

## Technical QA before calling it done

- Duration matches narration + tail within 0.5 s; audio and video streams the same length.
- `ffprobe` shows 24 fps, yuv420p, 48 kHz AAC.
- `noesis-sound/scripts/audio_qa.py render/final.mp4` passes.
- Spot-check frames at each chapter card and at every hero beat (export stills to `render/checks/`).
- Sync check: at 5 hero beats, the on-screen action happens within 2 frames of the word that names it.

## Optional: Remotion

Remotion (remotion.dev) is good for typography, chapter cards, maps and captions as code. It is free for individuals
and companies of up to 3 people; larger companies need a license. Use it as a layer (render overlays with alpha and
composite with FFmpeg) rather than replacing the cairo renderer. Official skills: `npx remotion skills add`
(repo has no open-source license file; install from upstream, do not copy into this repo).
