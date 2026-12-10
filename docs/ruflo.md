# Ruflo ("Flow") i NOESIS video

**Ukratko: Ruflo ne pravi video. Ne treba nam sad.**

Ruflo (github.com/ruvnet/ruflo, MIT, ranije "Claude Flow") je "meta-harness" za Claude Code: roj agenata (swarm),
memorija, hookovi, MCP server i rutiranje modela (Claude, GPT, Gemini, lokalni modeli preko Ollama).
`npx ruflo init` dodaje ~98 agenata, 60+ komandi, 27 hookova, daemon i prepravlja `.claude/` i `CLAUDE.md` u folderu.

Šta NE radi: ne renderuje video, ne pravi glas, ne pravi zvuk. Jedini medijski plugin, `ruflo-music`, šalje sve na
plaćeni udaljeni servis (Cognitum Music, MiniMax), što ne ide uz "nula troškova".

Gde bi teoretski pomogao:
- kritičar u posebnom agentu (nezavisna ocena) -> Claude Code to već ima kroz subagente
- paralelno generisanje TTS takeova -> obična Python petlja je dovoljna
- jeftiniji model za proste korake -> korisno tek kad budemo pravili mnogo epizoda

Rizik: puno hookova i automatike u istom folderu gde je NOESIS, više tokena po zadatku, teže je videti šta se
desilo kad nešto pukne.

**Preporuka:** ne instalirati u `D:\CLAUDE\noesis-pilot`. Ako želiš da probaš, samo plugin varijanta
(`/plugin install ruflo-core@ruflo`) u posebnom test folderu. Vratiti se na Ruflo kad budemo imali 5+ epizoda i
ponovljiv pipeline koji vredi automatizovati.
