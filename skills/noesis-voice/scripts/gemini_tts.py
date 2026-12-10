#!/usr/bin/env python3
"""NOESIS voice actor on Gemini TTS (free tier of the Gemini API).

Reads a NOESIS script.md (beat format, see noesis-storyteller) or a beats.json, and renders every spoken beat as
a per-beat acting direction, then builds one narration WAV with the written pauses.

Default --mode run: consecutive beats of one speaker go in ONE request as styled parts (free tier is only about
10 requests per day per model). --mode beat: one request per beat, with --takes.

    export GEMINI_API_KEY=...            # never write the key into a file in the repo
    python gemini_tts.py script.md --cast cast.json --out vo/ [--takes 2] [--only b001-b020] [--model gemini-3.8-flash-tts]

cast.json maps speakers to a Gemini voice and a standing style (short, the per-beat direction is added to it):
    {"NARRATOR": {"voice": "Charon", "style": "warm, curious documentary storyteller"},
     "ZEUS": {"voice": "Algenib", "style": "cold, regal, slow"}}

Output: vo/takes/run_<first>-<last>.wav (run mode) or <beat>_<take>.wav (beat mode), vo/narration.wav,
vo/timeline.json (start/end seconds in narration.wav). Only the Python standard library is used.
"""
import argparse
import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import wave

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
BEAT_RE = re.compile(r"^(b\d+[a-z]?)\s+(?:@(\w+)\s+)?\[([^\]]*)\]\s*(.*)$")
RATE = 24000

PACE = {"very slow": "very slowly", "slow": "slowly", "medium": "at a natural pace", "normal": "at a natural pace",
        "fast": "quickly", "very fast": "very quickly"}
VOLUME = {"whisper": "in a whisper", "low": "quietly", "normal": "", "loud": "with a raised, strong voice",
          "shout": "shouting"}


def parse_script(path):
    beats = []
    if path.endswith(".json"):
        for b in json.load(open(path, encoding="utf-8")):
            v = b.get("voice", {})
            beats.append({"id": b["id"], "speaker": b.get("speaker", "NARRATOR"), "text": b["line"],
                          "emotion": b.get("emotion", ""), "pace": v.get("pace", "medium"),
                          "volume": v.get("volume", "normal"), "pause_after": v.get("pause_after_s", 0.25),
                          "style": v.get("style")})
        return beats
    for raw in open(path, encoding="utf-8"):
        m = BEAT_RE.match(raw.strip())
        if not m:
            continue
        bid, spk, direction, text = m.groups()
        p = re.match(r"^beat\s*([\d.]+)?$", direction.strip())
        if p:
            if beats:
                beats[-1]["pause_after"] += float(p.group(1) or 0.8)
            continue
        d = [x.strip() for x in direction.split("|")] + ["", "", ""]
        text = re.sub(r"<!--.*?-->|\{rehook\}", "", text).strip().strip('"')
        beats.append({"id": bid, "speaker": spk or "NARRATOR", "text": text, "emotion": d[0], "pace": d[1] or "medium",
                      "volume": d[2] or "normal", "pause_after": 0.25, "style": None})
    return beats


def style_for(beat, cast):
    if beat.get("style"):
        return beat["style"]
    base = cast.get(beat["speaker"], cast.get("NARRATOR", {})).get("style", "")
    parts = [beat["emotion"], PACE.get(beat["pace"], beat["pace"]), VOLUME.get(beat["volume"], beat["volume"])]
    direction = ", ".join(p for p in parts if p)
    return f"{base}; {direction}" if base else direction


def call(model, key, text, voice, style, attempt_legacy=False):
    if not attempt_legacy:
        body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": style}}]}],
                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voice}}}}
    else:  # older request shape: style as a spoken-instruction prefix, prebuilt voice config
        body = {"contents": [{"parts": [{"text": f"Say this {style}: {text}"}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(API.format(model=model), data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    part = d["candidates"][0]["content"]["parts"][0]["inlineData"]
    raw = base64.b64decode(part["data"])
    if raw[:4] == b"RIFF":
        with wave.open(io.BytesIO(raw)) as w:
            return w.readframes(w.getnframes()), w.getframerate()
    m = re.search(r"rate=(\d+)", part.get("mimeType", ""))
    return raw, int(m.group(1)) if m else RATE


def synth(model, key, text, voice, style, retries=6):
    legacy = False
    for i in range(retries):
        try:
            return call(model, key, text, voice, style, legacy)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 400 and not legacy:
                print(f"    400 on new request shape ({msg[:120]}), trying legacy shape", file=sys.stderr)
                legacy = True
                continue
            if e.code in (429, 500, 503):
                wait = min(90, 8 * (i + 1))
                print(f"    HTTP {e.code}, waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise SystemExit(f"HTTP {e.code}: {msg}")
        except (KeyError, IndexError):
            print("    empty audio, retrying", file=sys.stderr)
            time.sleep(3)
    raise SystemExit("giving up after retries")


def write_wav(path, pcm, rate=RATE):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def call_parts(model, key, parts, voice, retries=6):
    """One request, many styled parts, one voice. Returns pcm bytes. Saves quota (free tier: ~10 requests/day/model)."""
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voice}}}}
    for i in range(retries):
        req = urllib.request.Request(API.format(model=model), data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.load(r)
            pcm = b""
            for part in d["candidates"][0]["content"]["parts"]:
                raw = base64.b64decode(part["inlineData"]["data"])
                if raw[:4] == b"RIFF":
                    with wave.open(io.BytesIO(raw)) as w:
                        raw = w.readframes(w.getnframes())
                pcm += raw
            return pcm
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            if e.code == 429 and "per day" in msg:
                raise SystemExit(f"daily free quota for {model} used up; rerun tomorrow or use --model with another TTS model")
            if e.code in (429, 500, 503):
                time.sleep(min(90, 10 * (i + 1)))
                continue
            raise SystemExit(f"HTTP {e.code}: {msg[:300]}")
    raise SystemExit("giving up after retries")


def runs(beats, max_words=450):
    """Group consecutive beats of the same speaker into runs (one request each)."""
    out = []
    for b in beats:
        n = len(b["text"].split())
        if out and out[-1]["speaker"] == b["speaker"] and out[-1]["words"] + n <= max_words:
            out[-1]["beats"].append(b)
            out[-1]["words"] += n
        else:
            out.append({"speaker": b["speaker"], "beats": [b], "words": n})
    return out


def in_range(bid, rng):
    if not rng:
        return True
    num = lambda x: int(re.match(r"b(\d+)", x).group(1))
    a, _, b = rng.partition("-")
    return num(a) <= num(bid) <= num(b or a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--cast", required=True)
    ap.add_argument("--out", default="vo")
    ap.add_argument("--model", default="gemini-3.8-flash-tts")
    ap.add_argument("--takes", type=int, default=1)
    ap.add_argument("--only", help="beat range like b001-b020")
    ap.add_argument("--pick", help="picks.json {beat: take letter}; default take a")
    ap.add_argument("--sleep", type=float, default=1.0, help="seconds between requests (free tier rate limit)")
    ap.add_argument("--mode", choices=["beat", "run"], default="run",
                    help="run: one request per same-speaker run of beats, each beat a styled part (saves quota); "
                         "beat: one request per beat (best control, needs paid tier or many days)")
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("set GEMINI_API_KEY in the environment")
    cast = json.load(open(a.cast, encoding="utf-8"))
    beats = [b for b in parse_script(a.script) if in_range(b["id"], a.only)]
    os.makedirs(os.path.join(a.out, "takes"), exist_ok=True)
    picks = json.load(open(a.pick)) if a.pick else {}

    if a.mode == "run":
        out, timeline = bytearray(), []
        for i, r in enumerate(runs(beats)):
            first, last = r["beats"][0]["id"], r["beats"][-1]["id"]
            path = os.path.join(a.out, "takes", f"run_{first}-{last}.wav")
            voice = cast.get(r["speaker"], cast["NARRATOR"])["voice"]
            if not os.path.exists(path):
                # no inline pause tags: the model sometimes speaks them aloud. Ellipses carry short pauses;
                # long written pauses are inserted as real silence between runs only.
                parts = [{"text": b["text"] + (" ..." if b["pause_after"] >= 0.6 else ""),
                          "speech_metadata": {"style": style_for(b, cast)}} for b in r["beats"]]
                print(f"run {first}-{last} [{r['speaker']}] {r['words']} words")
                write_wav(path, call_parts(a.model, key, parts, voice))
                time.sleep(a.sleep)
            with wave.open(path) as w:
                pcm = w.readframes(w.getnframes())
            start = len(out) / 2 / RATE
            out += pcm
            timeline.append({"run": f"{first}-{last}", "speaker": r["speaker"], "start": round(start, 3),
                             "end": round(len(out) / 2 / RATE, 3)})
            out += b"\x00\x00" * int(RATE * max(0.35, r["beats"][-1]["pause_after"]))
        write_wav(os.path.join(a.out, "narration.wav"), bytes(out))
        json.dump(timeline, open(os.path.join(a.out, "timeline.json"), "w"), indent=1)
        print(f"narration.wav {len(out)/2/RATE:.1f} s, {len(timeline)} runs (= requests)")
        return

    for b in beats:
        voice = cast.get(b["speaker"], cast["NARRATOR"])["voice"]
        style = style_for(b, cast)
        for t in range(a.takes):
            letter = "abcdefgh"[t]
            path = os.path.join(a.out, "takes", f"{b['id']}_{letter}.wav")
            if os.path.exists(path):
                continue
            print(f"{b['id']}_{letter} [{b['speaker']}/{voice}] {style} :: {b['text'][:60]}")
            pcm, rate = synth(a.model, key, b["text"], voice, style)
            write_wav(path, pcm, rate)
            json.dump({"beat": b, "voice": voice, "style": style, "model": a.model, "rate": rate},
                      open(path[:-4] + ".json", "w"), indent=1)
            time.sleep(a.sleep)

    # build narration with written pauses
    out, timeline, pos = bytearray(), [], 0
    for b in beats:
        letter = picks.get(b["id"], "a")
        path = os.path.join(a.out, "takes", f"{b['id']}_{letter}.wav")
        with wave.open(path) as w:
            pcm = w.readframes(w.getnframes())
        start = len(out) / 2 / RATE
        out += pcm
        timeline.append({"id": b["id"], "speaker": b["speaker"], "start": round(start, 3),
                         "end": round(len(out) / 2 / RATE, 3), "text": b["text"]})
        out += b"\x00\x00" * int(RATE * b["pause_after"])
    write_wav(os.path.join(a.out, "narration.wav"), bytes(out))
    json.dump(timeline, open(os.path.join(a.out, "timeline.json"), "w"), indent=1)
    print(f"narration.wav {len(out)/2/RATE:.1f} s, {len(beats)} beats")


if __name__ == "__main__":
    main()
