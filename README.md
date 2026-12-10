# NOESIS skills

Claude Code skillovi za **NOESIS**: duge (12-30 min) animirane sage (serijali) o mitologiji, religiji i starim idejama,
ispričane kao priče, u stilu silueta sa grčkih vaza.

Napravljeno od najboljih delova GitHub repoa iz ChatGPT "NOESIS V2" paketa (proverene licence, ništa nije pokretano
na slepo) i prilagođeno našem pipeline-u (cairo renderer, Gemini TTS, FFmpeg; Chatterbox/Qwen3-TTS lokalno kao rezerva).

## Skillovi

| Skill | Šta radi |
|---|---|
| `noesis-pipeline` | Ruter: redosled koraka i kapije kvaliteta. Kreni odavde |
| `noesis-showrunner` | Koji mit, da li drži 20 min (test 35 bodova), plan serijala, slate epizoda |
| `noesis-archive` | Izvori: najstarija verzija mita vs kasnije izmišljotine, tabela tvrdnji |
| `noesis-storyteller` | Naslov + thumbnail, 5 hookova, činovi i poglavlja, re-hook na 60-90 s, narator sa ličnošću, likovi govore, `script_lint.py` |
| `noesis-critic` | Ocena 100 bodova, prolaz 85, dokazi za svaku ocenu, lista popravki |
| `noesis-director` | Scenario -> kadrovi: emocija, kamera, pokret likova, paralaks, zvuk po beatu (`beats.json`) |
| `noesis-voice` | Gemini TTS (besplatno) sa dizajniranim glasovima, režija po beatu, `gemini_tts.py`, `listen_qa.py` |
| `noesis-sound` | 5 stemova, ducking, tišina kao efekat, -14 LUFS, evidencija licenci. Sadrži `noesis_mix.py` i `audio_qa.py` |
| `noesis-editor` | Sklapanje i render: tajming iz glasa, pravila slike, 720p pregled, finalni export, tehnička provera |

## Instalacija (Windows, kućni PC)

U PowerShell-u, iz foldera ovog repoa:

```powershell
.\install.ps1 -Project D:\CLAUDE\noesis-pilot
```

Kopira `skills\*` u `D:\CLAUDE\noesis-pilot\.claude\skills\`. Posle toga u Claude Code-u u tom folderu:
"Napravi epizodu o Prometeju po noesis-pipeline".

Skripte za zvuk traže: Python 3.10+, `pip install numpy soundfile`, i FFmpeg na PATH-u.

## Preporučeni dodaci (instaliraj sa originalnog izvora, ne kopiraj ovde)

- yaxeen/storytelling-skills: `long-form-youtube`, `retention-audit`, `titles-and-thumbnails` (MIT)
- earshot (MIT) za zvučne efekte: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`
- sergebulaev/youtube-skills (MIT) za naslove i opise kad krenemo da objavljujemo

## Dokumenti

- [docs/v3-research.md](docs/v3-research.md): KinoMakesSense, glasovi, alati, zašto je ovako (decembar 2026)

- [docs/repo-audit.md](docs/repo-audit.md): šta je u svakom repou, licence, odluke
- [docs/ruflo.md](docs/ruflo.md): da li nam Ruflo ("Flow") treba za video
- `templates/`: primeri `beats.json`, `cues.json`, `licenses.csv`, `episodes.csv`

Licenca: MIT. Delovi su adaptirani iz MIT projekata, vidi [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
