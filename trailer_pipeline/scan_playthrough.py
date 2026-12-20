# -*- coding: utf-8 -*-
"""
scan_playthrough.py
===================
Fast timeline & audio scan of the complete 4K English Bandicam playthrough
for S.A.N.T.A. v2.077 Trailer production.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

WORK_DIR = pathlib.Path(__file__).resolve().parent
SCAN_DIR = WORK_DIR / "scan"
SRC_MP4 = pathlib.Path(r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-12-20 04-25-04-780.mp4")

FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"
FFPROBE_BIN = shutil.which("ffprobe") or r"C:\ProgramData\chocolatey\bin\ffprobe.EXE"

TILE_W, TILE_H = 384, 216
COLS = 6
STEP_SEC = 10


def check_env() -> dict:
    info = {}
    try:
        import playwright  # noqa: F401
        info["playwright"] = True
    except Exception as e:
        info["playwright"] = f"MISSING: {e}"
    info["PIL"] = True
    info["numpy"] = True
    try:
        out = subprocess.check_output([FFMPEG_BIN, "-v", "error", "-hide_banner", "-encoders"], text=True)
        info["h264_nvenc"] = "h264_nvenc" in out
    except Exception as e:
        info["h264_nvenc"] = f"ERR: {e}"
    return info


def extract_tile(args: tuple[int, pathlib.Path]) -> tuple[int, pathlib.Path]:
    t, out_dir = args
    dst = out_dir / f"f_{t:04d}.jpg"
    cmd = [
        FFMPEG_BIN, "-y", "-loglevel", "error",
        "-ss", f"{t:.2f}",
        "-i", str(SRC_MP4),
        "-frames:v", "1",
        "-vf", f"scale={TILE_W}:{TILE_H}",
        "-q:v", "4",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
    return t, dst


def build_sheet(tiles: list[tuple[int, pathlib.Path]], out_jpg: pathlib.Path) -> None:
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE_W, rows * TILE_H), (10, 12, 16))
    draw = ImageDraw.Draw(sheet)
    for i, (t, p) in enumerate(tiles):
        r, c = divmod(i, COLS)
        x, y = c * TILE_W, r * TILE_H
        if p.exists():
            im = Image.open(p).convert("RGB")
            sheet.paste(im, (x, y))
        mm, ss = divmod(t, 60)
        label = f"t={t:04d}s ({mm:02d}:{ss:02d})"
        draw.rectangle([x + 4, y + 4, x + 150, y + 24], fill=(0, 0, 0))
        draw.text((x + 8, y + 8), label, fill=(255, 230, 60))
    sheet.save(out_jpg, quality=88)
    print(f"[SHEET OK] {out_jpg.name} | {len(tiles)} tiles | {out_jpg.stat().st_size} B")


def scan_audio_windows() -> list[dict]:
    sr = 8000
    cmd = [
        FFMPEG_BIN, "-v", "error",
        "-i", str(SRC_MP4),
        "-vn", "-ar", str(sr), "-ac", "1", "-f", "f32le", "-",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    win = int(0.5 * sr)
    active_bins = []
    for i in range(0, len(arr) - win, win):
        rms = float(np.sqrt(np.mean(arr[i : i + win] ** 2) + 1e-12))
        db = 20.0 * np.log10(rms)
        if db > -28.0:
            active_bins.append((i / sr, (i + win) / sr, db))

    # Merge contiguous gaps < 1.0 s
    merged: list[dict] = []
    for st, en, db in active_bins:
        if merged and (st - merged[-1]["end"]) < 1.0:
            merged[-1]["end"] = en
            merged[-1]["peak_db"] = max(merged[-1]["peak_db"], db)
        else:
            merged.append({"start": st, "end": en, "peak_db": db})

    windows = []
    for w in merged:
        dur = round(w["end"] - w["start"], 2)
        if dur >= 2.0:
            windows.append({
                "start": round(w["start"], 2),
                "end": round(w["end"], 2),
                "dur": dur,
                "peak_db": round(w["peak_db"], 1),
            })
    return windows


def main() -> None:
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    env = check_env()
    print("ENV CHECK:", json.dumps(env))
    assert SRC_MP4.is_file(), f"Missing source MP4: {SRC_MP4}"

    times = list(range(0, 1156, STEP_SEC))
    part1_times = [t for t in times if t < 580]
    part2_times = [t for t in times if t >= 580]
    print(f"Extracting {len(times)} tiles (part1={len(part1_times)}, part2={len(part2_times)})...")

    with tempfile.TemporaryDirectory(prefix="santa_scan_") as td:
        td_p = pathlib.Path(td)
        with ThreadPoolExecutor(max_workers=6) as pool:
            extracted = dict(pool.map(extract_tile, [(t, td_p) for t in times]))
        build_sheet([(t, extracted[t]) for t in part1_times], SCAN_DIR / "scan_part1_0000_0580s.jpg")
        build_sheet([(t, extracted[t]) for t in part2_times], SCAN_DIR / "scan_part2_0580_1156s.jpg")

    print("Scanning audio windows (0.5 s RMS > -28 dBFS, gap < 1.0 s, dur >= 2.0 s)...")
    windows = scan_audio_windows()
    out_json = SCAN_DIR / "audio_windows.json"
    out_json.write_text(json.dumps({"env": env, "source": str(SRC_MP4), "windows": windows}, indent=2), encoding="utf-8")
    print(f"[AUDIO OK] {len(windows)} windows -> {out_json}")
    for w in windows:
        m1, s1 = divmod(int(w["start"]), 60)
        m2, s2 = divmod(int(w["end"]), 60)
        print(f"  {w['start']:7.1f}..{w['end']:7.1f}s ({m1:02d}:{s1:02d}-{m2:02d}:{s2:02d}) dur={w['dur']:5.1f}s peak={w['peak_db']:5.1f}dB")


if __name__ == "__main__":
    main()
