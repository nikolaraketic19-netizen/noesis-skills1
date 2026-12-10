#!/usr/bin/env python3
"""Let a Gemini model listen to audio files and answer a question (transcribe, find timestamps, judge delivery).

    export GEMINI_API_KEY=...
    python listen_qa.py "Transcribe verbatim with timestamps. Flag spoken stage directions." vo/narration.wav
    python listen_qa.py --model gemini-3.5-flash "Rank these takes for acted, not read, delivery" a.wav b.wav

Uses the free text model quota (separate from the TTS quota). The model's timestamps are approximate (+-0.3 s):
snap cuts to the nearest silence. Its taste is a second opinion, not the final word: human ears decide hero lines.
Standard library only. Keep each file under ~15 MB (inline upload limit); split longer audio.
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("prompt")
ap.add_argument("files", nargs="+")
ap.add_argument("--model", default="gemini-3.5-flash")
a = ap.parse_args()
key = os.environ.get("GEMINI_API_KEY") or sys.exit("set GEMINI_API_KEY")
parts = [{"text": a.prompt}]
for f in a.files:
    mime = "audio/mpeg" if f.lower().endswith(".mp3") else "audio/wav"
    parts += [{"text": f"FILE: {os.path.basename(f)}"},
              {"inline_data": {"mime_type": mime, "data": base64.b64encode(open(f, "rb").read()).decode()}}]
body = json.dumps({"contents": [{"parts": parts}]}).encode()
url = f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent"
for i in range(5):
    try:
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
        d = json.load(urllib.request.urlopen(req, timeout=300))
        print(d["candidates"][0]["content"]["parts"][0]["text"])
        break
    except urllib.error.HTTPError as e:
        if e.code in (429, 500, 503):
            time.sleep(10 * (i + 1))
            continue
        sys.exit(f"HTTP {e.code}: {e.read()[:300]}")
