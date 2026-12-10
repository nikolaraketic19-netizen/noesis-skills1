#!/usr/bin/env python3
"""NOESIS script lint: checks a script.md written in the NOESIS beat format.

Beat lines look like:
    b031 [wry | medium | normal] So Kronos does the only logical thing. {rehook}
    b034 @RHEA [desperate | fast | whisper] "Not this one."
    b033 [beat 1.0]
Chapter headings start with '#'. Everything else is ignored.

Usage: python script_lint.py script.md [--target-min 20] [--wpm 150] [--json report.json]
Prints ERROR / WARN / INFO lines and a summary; exit code 1 if any ERROR.
No third-party dependencies.
"""
import argparse
import json
import re
import statistics
import sys

BANNED_PATTERNS = [
    (r"\bit'?s not (just )?\w+[^.]{0,40}, it'?s\b", "'It's not X, it's Y'"),
    (r"\bno \w+\. no \w+\. just\b", "'No X. No Y. Just Z.'"),
    (r"\bthe result\?", "'The result?'"),
    (r"\bin a world where\b", "'In a world where'"),
    (r"^\s*imagine\b", "'Imagine...' opener"),
    (r"\blet'?s dive in\b", "'Let's dive in'"),
    (r"\blittle did (he|she|they|anyone) know\b", "'little did they know'"),
    (r"\band that changes everything\b", "'And that changes everything'"),
    (r"\bbuckle up\b", "'buckle up'"),
    (r"\b(delve|delves|delving|tapestry|testament to|realm|embark|intricate|pivotal|crucial|unravel|enigmatic)\b",
     "AI-tell word"),
    (r"—|–| -- ", "dash (TTS pauses badly; use comma or full stop)"),
]

BEAT_RE = re.compile(r"^(b\d+[a-z]?)\s+(?:@(\w+)\s+)?\[([^\]]*)\]\s*(.*)$")
PAUSE_RE = re.compile(r"^beat\s*([\d.]+)?$")


def words(text):
    return re.findall(r"[A-Za-z0-9']+", text)


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if words(p)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--target-min", type=float, default=20.0)
    ap.add_argument("--wpm", type=float, default=150.0)
    ap.add_argument("--json")
    a = ap.parse_args()

    beats, chapters, issues = [], [], []
    t = 0.0  # running estimated time in seconds
    with open(a.script, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            if line.startswith("#"):
                chapters.append({"title": line.lstrip("# ").strip(), "start_s": t, "line": n, "words": 0})
                continue
            m = BEAT_RE.match(line.strip())
            if not m:
                continue
            bid, speaker, direction, text = m.groups()
            pm = PAUSE_RE.match(direction.strip())
            if pm:
                dur = float(pm.group(1) or 0.8)
                beats.append({"id": bid, "pause": dur, "t": t, "line": n})
                t += dur
                continue
            rehook = "{rehook}" in text
            text_clean = re.sub(r"<!--.*?-->|\{rehook\}", "", text).strip()
            w = len(words(text_clean))
            dur = w / a.wpm * 60.0
            d = [x.strip() for x in direction.split("|")]
            if len(d) != 3:
                issues.append(("WARN", n, f"{bid}: direction should be [emotion | pace | volume], got [{direction}]"))
            beats.append({"id": bid, "speaker": speaker or "NARRATOR", "dir": d, "text": text_clean, "words": w,
                          "t": t, "rehook": rehook, "line": n, "question": text_clean.endswith("?")})
            if chapters:
                chapters[-1]["words"] += w
            t += dur
            low = text_clean.lower()
            for pat, name in BANNED_PATTERNS:
                if re.search(pat, low if "\\u" not in pat else text_clean, re.I | re.M):
                    issues.append(("ERROR", n, f"{bid}: banned pattern {name}: \"{text_clean[:70]}\""))
            if w > 40:
                issues.append(("WARN", n, f"{bid}: {w} words in one beat; split it (one event or idea per beat)"))

    spoken = [b for b in beats if "text" in b]
    if not spoken:
        print("ERROR: no beats found. Check the format (see docstring).")
        return 1
    total_words = sum(b["words"] for b in spoken)
    total_s = t
    target_s = a.target_min * 60

    # length
    if abs(total_s - target_s) > 0.2 * target_s:
        issues.append(("WARN", 0, f"estimated length {total_s/60:.1f} min vs target {a.target_min:.0f} min"))

    # sentence rhythm
    lens = [len(words(s)) for b in spoken if b["speaker"] == "NARRATOR" for s in sentences(b["text"])]
    sd = statistics.pstdev(lens) if len(lens) > 1 else 0
    if sd < 4:
        issues.append(("WARN", 0, f"sentence length too even (stdev {sd:.1f} words); vary short and long lines"))
    run = 0
    for b in spoken:
        for s in sentences(b["text"]):
            run = run + 1 if len(words(s)) <= 3 else 0
            if run == 3:
                issues.append(("WARN", b["line"], f"{b['id']}: three fragments in a row"))

    # re-hook spacing
    marks = [b["t"] for b in spoken if b["rehook"] or b["question"] or b["speaker"] != "NARRATOR"]
    marks = [0.0] + marks + [total_s]
    worst_gap, worst_at = 0, 0
    for x, y in zip(marks, marks[1:]):
        if y - x > worst_gap:
            worst_gap, worst_at = y - x, x
    early = [m for m in marks if 0 < m <= 120]
    if worst_gap > 120:
        issues.append(("ERROR", 0, f"no re-hook/question/character line for {worst_gap:.0f} s from {worst_at/60:.1f} min"))
    elif worst_gap > 90:
        issues.append(("WARN", 0, f"longest re-hook gap {worst_gap:.0f} s from {worst_at/60:.1f} min"))
    if len(early) < 4:
        issues.append(("WARN", 0, f"only {len(early)} re-hooks in the first 2 min (aim for 4+)"))

    # characters and narrator personality
    char_lines = [b for b in spoken if b["speaker"] != "NARRATOR"]
    if len(char_lines) < 3 and a.target_min >= 12:
        issues.append(("WARN", 0, f"only {len(char_lines)} character lines; aim for 3-6 so gods are heard, not described"))
    questions = [b for b in spoken if b["question"] and b["speaker"] == "NARRATOR" and re.search(r"\byou\b", b["text"], re.I)]
    if len(questions) > 3:
        issues.append(("WARN", 0, f"{len(questions)} direct questions to the viewer; max 3"))

    # emotional variety: consecutive same emotion
    same = 0
    for p, q in zip(spoken, spoken[1:]):
        same = same + 1 if p["dir"][:1] == q["dir"][:1] else 0
        if same == 5:
            issues.append(("WARN", q["line"], f"{q['id']}: 6 beats in a row with emotion '{q['dir'][0]}'"))

    # pauses
    pauses = [b for b in beats if "pause" in b]
    if len(pauses) < total_s / 60:
        issues.append(("WARN", 0, f"{len(pauses)} written pauses for {total_s/60:.0f} min; mark silence around turns"))

    # chapters
    for c, nxt in zip(chapters, chapters[1:] + [{"start_s": total_s}]):
        c["dur_s"] = nxt["start_s"] - c["start_s"]
        if c["dur_s"] > 330:
            issues.append(("WARN", c["line"], f"chapter '{c['title']}' runs {c['dur_s']/60:.1f} min; split or add a turn"))

    for lvl, n, msg in issues:
        print(f"{lvl:5} line {n:>4}: {msg}" if n else f"{lvl:5}           {msg}")
    print("-" * 70)
    print(f"beats {len(spoken)} | words {total_words} | est. {total_s/60:.1f} min at {a.wpm:.0f} wpm | "
          f"chapters {len(chapters)} | character lines {len(char_lines)} | re-hook marks {len(marks)-2} | "
          f"longest gap {worst_gap:.0f} s | sentence stdev {sd:.1f}")
    for c in chapters:
        print(f"  {c['start_s']/60:5.1f} min  {c.get('dur_s', 0)/60:4.1f} min  {c['title']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"issues": issues, "words": total_words, "est_min": total_s / 60, "chapters": chapters}, f, indent=1)
    return 1 if any(i[0] == "ERROR" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
