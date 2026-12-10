---
name: noesis-director
description: Use after a NOESIS script passes the critic to turn script beats into a shot and performance plan (beats.json) with emotion, camera, character motion, parallax layers, atmosphere and sound intent per beat, so that key story events are visible on screen, not only narrated.
---

# NOESIS director

The director decides what the viewer **sees and feels** in each beat. The rule from the V2 brief: if Orpheus turns
around, we watch him turn and watch Eurydice fade, in that order. No 60-second zooms into still pictures.

## Inputs and output

Input: `script.md` (beats with `[emotion | pace | volume]`), `sources.md` (visual references).
Output: `beats.json`, one object per beat:

```json
{
  "id": "b07",
  "line": "The exit was right in front of him.",
  "emotion": "tension", "intensity": 8,
  "voice": {"pace": "slow", "volume": "low", "pause_after_s": 0.8, "emphasis": ["right"]},
  "shot": {"size": "wide", "angle": "low", "camera": "slow push-in 4%", "duration_hint_s": 4},
  "layers": ["bg: underworld rock (parallax 0.2)", "mid: slope + shades (0.5)", "fg: Orpheus walking (1.0)", "fx: light portal grows"],
  "action": "Orpheus walks toward the light; Eurydice 2 body lengths behind, fading at the edges",
  "sound": {"ambience": "cave drip, low wind", "foley": "footsteps on stone, his only", "sfx": null, "music": "string drone thins to one note"},
  "on_screen_text": null,
  "renderer": "episode.walk_up(turn_at=null)"
}
```

## Directing rules

1. **Emotion curve first.** Plot intensity 1-10 for every beat before choosing shots. Two adjacent beats with the
   same emotion and intensity: change one or merge them. Peaks need valleys before them.
2. **Every key event is an action on screen**, placed on the beat where the narration names it (or a fraction of a
   second before, so the voice confirms what the eye saw).
3. **Motivated camera.** Push in for tension or realization; pull back for loneliness or scale; hold still for shock.
   A camera move must start or end with a story reason. No more than ~6 s without new motion, a new layer, a cut or a
   new sound.
4. **Parallax by depth layers** (bg 0.1-0.3, mid 0.5, fg 1.0) for every wide shot; atmosphere layers (smoke, ash,
   embers, dust in light) drift at their own speed.
5. **Shot grammar for long form:** wide to establish a new world, medium for action, close for decision and loss
   (a hand on the lyre, the eyes of the silhouette). Return to an establishing wide after each chapter card.
6. **Style lock:** Greek black-figure and red-figure vase look; terracotta, black, off-white, one accent light.
   Figures in profile like vase painting; motion in poses the renderer supports (walk, turn, reach, kneel, play lyre).
   Period-art inserts (real vase photos, public domain or licensed) as pattern interrupts at chapter breaks.
7. **Silence is a shot.** Mark at least one beat per chapter where music stops and only ambience or nothing remains.
8. **Openings:** for review, produce three 10-15 s openings from three different hooks, each with a different
   sound idea (silence-then-hit, heartbeat build, voice-only whisper).

## Visual modes for long form (rotate them)

A 20-minute episode cannot be 20 minutes of one look. Rotate between these modes, changing at least every 2-3
minutes, and use a mode change as the sag-point pattern interrupt:

| Mode | Use for |
|---|---|
| Animated vase scene (cairo renderer) | Story events: action, dialogue, turns |
| Map (terracotta on black, animated routes) | Journeys, wars, where a myth came from (Hittite Anatolia to Greece) |
| Family tree / cast card | When 4+ characters are in play; recaps at act breaks |
| Museum object insert (public domain photo, slow parallax) | Source twists: "this is the actual vase", Met Open Access (CC0) and Wikimedia Commons PD only, credited |
| Text of the source (a line of Hesiod on parchment texture) | Quoting the oldest version |
| Chapter card | Every chapter start, 2-3 s |

## Hand-off

`beats.json` drives `noesis-voice` (performance per beat), `noesis-sound` (cue list), and `noesis-editor` (scene
functions and timing). When a beat needs a pose or effect the renderer lacks, list it under `"renderer_todo"` so the
editor builds it instead of faking it with a zoom.
