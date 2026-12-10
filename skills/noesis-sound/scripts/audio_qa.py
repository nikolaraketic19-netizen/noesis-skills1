#!/usr/bin/env python3
"""Measure a final mix or MP4: integrated loudness, true peak, LRA, and long silences.

Usage: python audio_qa.py final.mp4 [--lufs -14] [--tp -1.0] [--max-silence 4.0]
Exit 0 = pass, 2 = fail. Needs ffmpeg on PATH.
"""
import argparse, json, re, subprocess, sys

ap = argparse.ArgumentParser(); ap.add_argument("file")
ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--tp", type=float, default=-1.0)
ap.add_argument("--max-silence", type=float, default=4.0)
a = ap.parse_args()
err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.file, "-af",
                      f"ebur128=peak=true,silencedetect=n=-50dB:d={a.max_silence}", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
summ = err[err.rfind("Summary:"):]
I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
sil = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
fails = []
if abs(I - a.lufs) > 1.0: fails.append(f"loudness {I} LUFS, target {a.lufs} +-1")
if TP > a.tp + 0.05: fails.append(f"true peak {TP} dBTP > {a.tp}")
if LRA < 4: fails.append(f"LRA {LRA} LU: too flat, no dynamics (aim 6-12 for documentary)")
rep = {"lufs": I, "true_peak": TP, "lra": LRA, f"silences_over_{a.max_silence}s_at": sil, "fails": fails}
print(json.dumps(rep, indent=2)); sys.exit(2 if fails else 0)
