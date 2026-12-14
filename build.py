#!/usr/bin/env python3
"""Narasi Sunda (edge-tts) + musik latar -> video jadi.
Butuh: ffmpeg, pip install edge-tts
Pakai: python build.py [su-ID-TutiNeural|su-ID-JajangNeural]
"""
import asyncio, json, subprocess, sys, pathlib
import edge_tts

VOICE = sys.argv[1] if len(sys.argv) > 1 else "su-ID-TutiNeural"
RATE = "-8%"            # sedikit lebih pelan supaya jelas
VIDEO = "jh-asisten-tutorial-lambat.mp4"
MUSIC = "musik-latar.mp3"
OUT = "jh-asisten-tutorial-final.mp4"
MAX_SPEEDUP = 1.25      # batas percepatan kalau narasi melebihi slot

segs = json.load(open("narasi.json", encoding="utf-8"))
tmp = pathlib.Path("tmp"); tmp.mkdir(exist_ok=True)

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                        "-of","csv=p=0",str(p)],capture_output=True,text=True)
    return float(r.stdout.strip())

async def make(i, s):
    raw = tmp / f"s{i}_raw.mp3"
    await edge_tts.Communicate(s["text"], VOICE, rate=RATE).save(str(raw))
    slot = s["end"] - s["start"] - 0.4
    d = dur(raw)
    fin = tmp / f"s{i}.mp3"
    if d > slot:
        f = min(d / slot, MAX_SPEEDUP)
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),
                        "-filter:a",f"atempo={f:.3f}",str(fin)],check=True)
        d2 = dur(fin)
        if d2 > slot + 0.4:
            print(f"! Segmen {i}: narasi {d2:.1f}s > slot {slot:.1f}s -> persingkat teks / tahan adegan")
    else:
        raw.replace(fin)
    return fin

async def main():
    files = [await make(i, s) for i, s in enumerate(segs)]
    cmd = ["ffmpeg","-y","-i",VIDEO,"-i",MUSIC]
    for f in files: cmd += ["-i", str(f)]
    parts, labels = [], []
    for i, s in enumerate(segs):
        ms = int((s["start"] + 0.3) * 1000)
        parts.append(f"[{i+2}:a]adelay={ms}|{ms},volume=1.6[v{i}]")
        labels.append(f"[v{i}]")
    n = len(segs)
    parts.append("".join(labels) + f"amix=inputs={n}:normalize=0[voice]")
    parts.append("[voice]asplit=2[vsc][vout]")
    parts.append("[1:a]volume=0.55[m]")
    parts.append("[m][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=500[duck]")
    parts.append("[duck][vout]amix=inputs=2:normalize=0:duration=longest[a]")
    cmd += ["-filter_complex",";".join(parts),"-map","0:v","-map","[a]",
            "-c:v","copy","-c:a","aac","-b:a","192k","-shortest",OUT]
    subprocess.run(cmd, check=True)
    print("Selesai ->", OUT)

asyncio.run(main())
