#!/usr/bin/env python3
"""NOESIS 5-stem mixer: narration, music, ambience, foley, sfx.

Usage:
  python noesis_mix.py cues.json --out audio/mix.wav [--stems audio/stems] [--lufs -14] [--tp -1.0]

cues.json:
{
  "sr": 48000,
  "length_s": 720.0,                      # optional; else end of last cue
  "narration": "vo/narration.wav",        # one file, starts at 0
  "music":    [{"file": "music/bed1.wav", "at": 0.0, "gain_db": -6, "fade_in": 2, "fade_out": 3, "until": 95.0}],
  "ambience": [{"file": "amb/cave.wav", "at": 0.0, "gain_db": -18, "loop": true, "until": 120.0, "fade_in": 1, "fade_out": 2}],
  "foley":    [{"file": "sfx/step1.wav", "at": 12.40, "gain_db": -10, "align": "peak"}],
  "sfx":      [{"file": "sfx/boom.wav",  "at": 51.00, "gain_db": -4,  "align": "peak"}],
  "silence":  [[50.2, 51.0]],             # optional: hard mute music+ambience in these spans (dramatic silence)
  "duck": {"music_db": -12, "ambience_db": -6, "attack": 0.08, "release": 0.6, "merge_gap": 0.6}
}
Paths are relative to the cues file. Needs numpy, soundfile, and ffmpeg on PATH (for loudnorm).
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

def load(path, sr):
    x, r = sf.read(path, always_2d=True, dtype="float32")
    x = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    if r != sr:  # simple linear resample; prefer pre-converting with ffmpeg for finals
        n = int(len(x) * sr / r)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype("float32")
    return x

def db(g): return 10 ** (g / 20)

def place(track, clip, start, sr, gain_db=0.0, fade_in=0.0, fade_out=0.0, until=None, loop=False):
    s = int(round(start * sr))
    if s >= len(track): return
    end = len(track) if until is None else min(len(track), int(until * sr))
    if loop and len(clip):
        reps = int(np.ceil((end - s) / len(clip)))
        clip = np.tile(clip, max(reps, 1))
    clip = clip[: max(0, end - s)].copy()
    if s < 0: clip, s = clip[-s:], 0
    n = len(clip)
    fi, fo = int(fade_in * sr), int(fade_out * sr)
    if fi:
        k = min(fi, n); clip[:k] *= np.linspace(0, 1, fi)[:k]
    if fo:
        k = min(fo, n); clip[n - k:] *= np.linspace(1, 0, fo)[fo - k:]
    track[s:s + n] += clip * db(gain_db)

def speech_mask(vo, sr, merge_gap):
    hop = int(0.02 * sr)
    frames = len(vo) // hop
    rms = np.sqrt(np.mean(vo[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    thr = max(np.percentile(rms, 95) * db(-30), 1e-4)
    on = rms > thr
    gap = int(merge_gap / 0.02)
    idx = np.flatnonzero(on)
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= gap: on[a:b] = True
    return np.repeat(on.astype("float32"), hop), hop

def envelope(mask, sr, depth_db, attack, release, n):
    m = np.zeros(n, dtype="float32"); m[: len(mask)] = mask[:n]
    env = np.zeros(n, dtype="float32")
    a, r = 1 - np.exp(-1 / (attack * sr)), 1 - np.exp(-1 / (release * sr))
    v = 0.0
    # vectorised in blocks would be faster; a 20 min mix at 48 kHz runs in ~10-20 s like this
    for i in range(0, n, 64):
        target = m[i]
        v += (target - v) * (1 - (1 - (a if target > v else r)) ** 64)
        env[i:i + 64] = v
    return db(depth_db * env)

def loudnorm(inp, out, lufs, tp):
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", inp, "-af",
                         f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    j = json.loads(p1[p1.rindex("{"): p1.rindex("}") + 1])
    af = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", inp, "-af", af,
                    "-ar", "48000", out], check=True)
    return j

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cues"); ap.add_argument("--out", required=True); ap.add_argument("--stems")
    ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--tp", type=float, default=-1.0)
    a = ap.parse_args()
    cfg = json.load(open(a.cues)); root = os.path.dirname(os.path.abspath(a.cues))
    sr = cfg.get("sr", 48000); P = lambda f: os.path.join(root, f)
    vo = load(P(cfg["narration"]), sr) if cfg.get("narration") else np.zeros(sr, "float32")
    ends = [len(vo) / sr]
    for k in ("music", "ambience", "foley", "sfx"):
        for c in cfg.get(k, []):
            ends.append(c.get("until") or c["at"] + sf.info(P(c["file"])).duration)
    n = int(sr * (cfg.get("length_s") or max(ends) + 1.0))
    stems = {k: np.zeros(n, "float32") for k in ("narration", "music", "ambience", "foley", "sfx")}
    stems["narration"][: min(n, len(vo))] = vo[:n]
    for k in ("music", "ambience", "foley", "sfx"):
        for c in cfg.get(k, []):
            clip = load(P(c["file"]), sr); at = c["at"]
            if c.get("align") == "peak": at -= int(np.argmax(np.abs(clip))) / sr
            place(stems[k], clip, at, sr, c.get("gain_db", 0), c.get("fade_in", 0), c.get("fade_out", 0),
                  c.get("until"), c.get("loop", False))
    d = cfg.get("duck", {})
    mask, _ = speech_mask(stems["narration"], sr, d.get("merge_gap", 0.6))
    for k, dflt in (("music", -12), ("ambience", -6)):
        stems[k] *= envelope(mask, sr, d.get(f"{k}_db", dflt), d.get("attack", 0.08), d.get("release", 0.6), n)
    for s0, s1 in cfg.get("silence", []):
        i0, i1 = int(s0 * sr), int(s1 * sr); r = int(0.05 * sr)
        for k in ("music", "ambience"):
            stems[k][max(0, i0 - r):i0] *= np.linspace(1, 0, i0 - max(0, i0 - r)); stems[k][i0:i1] = 0
    # audibility check: event sounds vs voice+music
    report = {"events_quiet": []}
    bed = stems["narration"] + stems["music"]
    for k in ("foley", "sfx"):
        for c in cfg.get(k, []):
            i = int(c["at"] * sr); w = slice(max(0, i - sr // 10), min(n, i + sr // 5))
            ev = np.sqrt(np.mean(stems[k][w] ** 2) + 1e-12); bg = np.sqrt(np.mean(bed[w] ** 2) + 1e-12)
            rel = 20 * np.log10(ev / bg)
            if rel < -20: report["events_quiet"].append({"stem": k, "at": c["at"], "rel_db": round(float(rel), 1)})
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for k, v in stems.items(): sf.write(os.path.join(a.stems, f"{k}.wav"), v, sr, subtype="PCM_24")
    mix = sum(stems.values())
    peak = float(np.abs(mix).max()) or 1.0
    if peak > 0.98: mix *= 0.98 / peak
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    sf.write(tmp, mix, sr, subtype="FLOAT")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    j = loudnorm(tmp, a.out, a.lufs, a.tp); os.unlink(tmp)
    report.update({"input_lufs": j["input_i"], "target_lufs": a.lufs, "out": a.out})
    print(json.dumps(report, indent=2))
    sys.exit(2 if report["events_quiet"] else 0)

if __name__ == "__main__":
    main()
