# Audit of the GitHub repos from the ChatGPT NOESIS V2 package

Checked 10 Dec 2026 by cloning each repo (shallow) and reading licenses, skill files and scripts. Nothing was
installed or executed. "Fit" is for NOESIS: long-form animated mythology documentaries with no camera footage.

## Skill repos

| Repo | License | What it really contains | Fit | Decision |
|---|---|---|---|---|
| yaxeen/storytelling-skills | MIT | 9 text-only skills: long-form-youtube (6-25 min structure, open-loop chain, sag point), storytelling-hooks (6 levers), retention-audit, titles-and-thumbnails, channel-formula; plus email, carousel and wireframe skills | **High** | Core ideas adapted into `noesis-storyteller`. Worth installing `long-form-youtube`, `retention-audit`, `titles-and-thumbnails` from upstream as-is too |
| salomonMuriel/media-production-skills | MIT | 5 deep skills (scriptwriting, video-director, voice-direction, sound-design, image-generation) with measurement-based QA. Scripts call ElevenLabs, OpenAI and OpenRouter (paid) and assume Remotion | **High (principles)**, low (scripts) | Principles adapted into voice, sound, storyteller (AI-tell ban list). Paid-API scripts not copied; our mixer is original |
| sergebulaev/youtube-skills | MIT | 20 YouTube packaging skills: title optimizer, description writer with chapters, hook scripter, thumbnail brief, channel optimizer | Medium | Use upstream for the publishing step (titles, descriptions) later |
| MuhammadaliNazarov/claude-video-skills | MIT | Personal Reels workflow for talking-head footage; a cinematic editor modeled on one YouTuber's look; bundled Manim skill | Low | Only the cut-grammar ideas (match cuts, smash cut to silence) used in `noesis-editor` |
| rediumvex/viral-hooks-skill | MIT | One short skill: 3 hook variants for short-form | Low | Covered by storyteller patterns |
| scrollmark/social-skills | MIT | 27 short-form social skills | Low now | Revisit when making Shorts |
| s77sh/viral-reel-playbook | MIT | One Reels scripting playbook | Low | Skip |
| askeditor/ai-video-editing-skills | MIT | 41 edits for talking-head video (cut pauses, captions, B-roll) | None | Skip: we have no camera footage |
| Viprasol-Tech/claude-video-editing-skills | MIT | Local editor for raw clips with style skins | None | Skip |
| remotion-dev/skills | No license file in repo (official Remotion) | 14 Remotion skills | Optional | Install upstream with `npx remotion skills add` only if we add Remotion. Remotion itself is free for individuals and companies up to 3 people |
| iCreos/openmontage | **AGPL-3.0** | Large agentic video pipeline (138 skills, ~600 code files) | Low | Skip: heavy, AGPL, overlaps our renderer |
| anthropics/skills (skill-creator) | Apache-2.0 | Official skill to create, test and improve skills | Useful | Already built into Claude; use it to iterate these skills |

## Audio, voice and alignment tools

| Repo | License | Notes | Decision |
|---|---|---|---|
| Leonxlnx/earshot | MIT | Local SFX generator: 922 sound designs rendered by code on CPU, from public-domain recordings; no audio files in the repo; output is ours. Core deps numpy/scipy/soundfile/soxr/numba. Optional "listen" extra pulls torch + Hugging Face models | **Yes**. Install on the home PC (`pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`). Install could not be tested from the cloud sandbox |
| jamiepine/voicebox | MIT | Desktop voice studio wrapping local TTS models (Qwen, Chatterbox and others) | Yes, for auditioning voices by ear on the home PC |
| diodiogod/TTS-Audio-Suite | MIT | ComfyUI node pack for many TTS engines | Skip unless we adopt ComfyUI |
| QwenLM/Qwen3-TTS | Apache-2.0 | Voice design and per-line emotion instructions | First voice upgrade (needs GPU, Hugging Face download) |
| resemble-ai/chatterbox | MIT | Emotion exaggeration control, cloning; outputs carry an inaudible watermark | Second voice upgrade |
| index-tts/index-tts | bilibili license with non-commercial terms | Emotion vectors | **Do not use** on a monetized channel |
| m-bain/whisperX | BSD-2-Clause | Word-level timestamps | Use for sync and captions |

## Security notes

- No skill repo was run. The skill files are Markdown instructions; the risk is in their scripts and in install
  one-liners (`curl ... | bash`, `npx ...@latest`). Read scripts before running and pin versions.
- Plugins and hooks run with your account's permissions. Install marketplace plugins only after reading them.
