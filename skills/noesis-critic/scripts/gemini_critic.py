#!/usr/bin/env python3
"""Independent second-opinion critic: sends the critic rubric, long-form reference, ledger and script to a Gemini
text model (a different model family than the writer), and prints critique_script.md.

    export GEMINI_API_KEY=...
    python gemini_critic.py --script script.md --ledger sources.md --title "..." [--minutes 17] > critique_script.md

Tries the models in order (free-tier pro models are often at quota; flash usually works). Standard library only.
Treat its score as one reviewer; the pipeline gate is still >= 85 with no hard fail.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
skills = os.path.dirname(os.path.dirname(here))
ap = argparse.ArgumentParser()
ap.add_argument("--script", required=True)
ap.add_argument("--ledger", required=True)
ap.add_argument("--title", required=True)
ap.add_argument("--minutes", type=float, default=20)
ap.add_argument("--models", default="gemini-3.1-pro-preview,gemini-3.5-flash")
a = ap.parse_args()
key = os.environ.get("GEMINI_API_KEY") or sys.exit("set GEMINI_API_KEY")
rd = lambda p: open(p, encoding="utf-8").read()
prompt = ("You are the NOESIS critic, an independent harsh reviewer. Follow this skill exactly:\n\n"
          + rd(os.path.join(skills, "noesis-critic", "SKILL.md"))
          + "\n\nLong-form reference:\n" + rd(os.path.join(skills, "noesis-storyteller", "references", "longform.md"))
          + f"\n\nEpisode: '{a.title}', about {a.minutes:.0f} min, faceless, animated Greek-vase silhouettes, AI narrator "
          "plus character voices. Script mode.\n\nClaims ledger:\n\n" + rd(a.ledger)
          + "\n\nscript.md:\n\n" + rd(a.script)
          + "\n\nOutput critique_script.md exactly in the skill's format. Also flag factual errors against your own "
          "knowledge of the primary sources.")
body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
for m in a.models.split(","):
    for i in range(3):
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                         data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=600))
            print(f"<!-- critic model: {m} -->\n" + d["candidates"][0]["content"]["parts"][0]["text"])
            sys.exit(0)
        except urllib.error.HTTPError as e:
            print(f"{m}: HTTP {e.code}", file=sys.stderr)
            if e.code == 429:
                break
            time.sleep(15)
sys.exit("no model answered")
