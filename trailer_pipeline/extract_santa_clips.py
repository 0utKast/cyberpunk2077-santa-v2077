# -*- coding: utf-8 -*-
"""
extract_santa_clips.py
======================
1. Cuts all 16 sequential native 4K UHD (3840x2160 @ 30 fps CFR) trailer clips
   from the complete 4K English Bandicam recording, summing to EXACTLY 130.00 s:
   - Muted (-an) clips -> KIT_CAMTASIA_TRAILER_SANTA_V2077_EN/02_CLIPS_VIDEO/
   - Full-audio clips -> KIT_CAMTASIA_TRAILER_SANTA_V2077_EN/02_CLIPS_VIDEO_CON_AUDIO_JUEGO/
2. Extracts 48 kHz stereo WAVs for all 6 LIVE character voice segments and
   ambient combat/puzzle beds, measuring exact speech onset/offset.
3. Saves trailer_santa_v2077/clips_manifest.json and audit_16_clips_start_mid_end.jpg.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_SANTA_V2077_EN"
CLIPS_MUTED_DIR = KIT_DIR / "02_CLIPS_VIDEO"
CLIPS_AUDIO_DIR = KIT_DIR / "02_CLIPS_VIDEO_CON_AUDIO_JUEGO"
LIVE_WAV_DIR = WORK_DIR / "live_audio_extracts"
MANIFEST_PATH = WORK_DIR / "clips_manifest.json"
QA_SHEET_PATH = WORK_DIR / "audit_16_clips_start_mid_end.jpg"

SRC_VIDEO = pathlib.Path(r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-12-20 04-25-04-780.mp4")

FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"
TOTAL_SEC = 130.0

# (idx, t0, t1, src_start, is_live_voice, amb_gain, sp_hint_a, sp_hint_b, slug, desc)
CLIPS_SPEC = [
    (1,    0.0,  12.2,   28.20, True,  0.00, 0.20, 11.80, "hook_ricky_holocall_LIVE",        "LIVE Ricky 'Bargains' Goya opening holocall (AD LINE // THE GLEN)"),
    (2,   12.2,  19.5,  160.00, False, 0.00, None,  None, "hero_the_glen_promenade",         "Sunlit neon crosswalk & The Glen skyline behind 4K Hero Title"),
    (3,   19.5,  28.0,  259.20, True,  0.00, 0.15,  8.20, "act1_ricky_plaza_comedy_LIVE",    "LIVE Ricky Goya face-to-face ('He's way worse: he's giving things away for free!')"),
    (4,   28.0,  35.0,  328.70, True,  0.00, 0.10,  6.30, "act1_burrito_machine_LIVE",       "LIVE Possessed Burrito Machine ('If you hear this... don't press the carol button')"),
    (5,   35.0,  40.5,  340.50, False, 0.00, None,  None, "act1_naughty_list_terminal",      "Night City Naughty List 2077 terminal & holiday clues"),
    (6,   40.5,  48.7,  409.00, True,  0.00, 0.10,  8.00, "act2_santa_optical_scan_LIVE",    "LIVE S.A.N.T.A. v2.077 reveal & Kiroshi scan ('military-grade tactical coal')"),
    (7,   48.7,  60.2,  421.80, True,  0.00, 0.10, 11.20, "act2_nicolas_rant_LIVE",          "LIVE Nicholas Noel pleading ('doomed at the birth registry... three weeks without a proper swear word')"),
    (8,   60.2,  67.2,  475.00, False, 0.00, None,  None, "act2_santa_monocle_closeup",      "Close-up of Nicholas Noel's Kiroshi monocle & KringleOS temple LED"),
    (9,   67.2,  75.7,  604.00, False, 0.18, None,  None, "act2a_philanthropist_atm_combat", "Act II-A Philanthropist ATM Scav shootout"),
    (10,  75.7,  80.7,  668.00, False, 0.10, None,  None, "act2b_confession_kiosk_puzzle",   "Act II-B Confession Kiosk non-combat holiday comedy mission"),
    (11,  80.7,  85.7,  776.00, False, 0.10, None,  None, "act2c_carol_repeater_silence",    "Act II-C Carol Repeater beacon sabotage"),
    (12,  85.7,  94.2,  921.00, False, 0.18, None,  None, "act3_relay_courtyard_raid",       "Act III Ad Relay Courtyard corporate security firefight"),
    (13,  94.2, 105.7,  985.70, True,  0.00, 0.10, 11.20, "act3_barbara_cat_offer_LIVE",     "LIVE Barbara Cat face-to-face corporate offer"),
    (14, 105.7, 114.7, 1015.00, False, 0.00, None,  None, "act4_console_three_endings",      "Act IV Ad Relay Console three-ending decision matrix"),
    (15, 114.7, 120.2, 1077.50, False, 0.00, None,  None, "act4_reward_card_ending_b",       "HUD Reward Summary Card & Ending B epilogue"),
    (16, 120.2, 130.0, 1120.50, False, 0.00, None,  None, "finale_tactical_coal_endcard",    "Iconic Tactical Coal pistol in-hand behind 4K Grand Finale Endcard"),
]


def fmt_mmss(sec: float) -> str:
    m = int(sec // 60)
    s = int(round(sec - m * 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m}m{s:02d}s"


def detect_nvenc() -> bool:
    try:
        out = subprocess.check_output([FFMPEG_BIN, "-v", "error", "-hide_banner", "-encoders"], text=True)
        return "h264_nvenc" in out
    except Exception:
        return False


def measure_speech_span(wav_path: pathlib.Path, hint_a: float, hint_b: float) -> tuple[float, float]:
    cmd = [FFMPEG_BIN, "-v", "error", "-i", str(wav_path), "-ar", "10000", "-ac", "1", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    step = 500  # 50 ms
    win_start = max(0.0, hint_a - 0.3)
    win_end = hint_b + 0.3
    active = []
    for i in range(0, len(arr) - step, step):
        t = i / 10000.0
        if t < win_start or t > win_end:
            continue
        db = 20.0 * np.log10(float(np.sqrt(np.mean(arr[i : i + step] ** 2) + 1e-12)))
        if db > -30.0:
            active.append(t)
    if not active:
        return hint_a, hint_b
    return round(max(0.0, active[0] - 0.12), 2), round(min(hint_b, active[-1] + 0.15), 2)


def process_clip(item: tuple, use_nvenc: bool) -> dict:
    idx, t0, t1, src_start, is_live, amb_gain, sp_a, sp_b, slug, desc = item
    dur = round(t1 - t0, 3)
    tag = f"clip_{idx:02d}_[{int(round(t0)):03d}s-{int(round(t1)):03d}s]_({fmt_mmss(t0)})_{slug}.mp4"
    muted_out = CLIPS_MUTED_DIR / tag
    audio_out = CLIPS_AUDIO_DIR / tag

    v_codec = (
        ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-pix_fmt", "yuv420p"]
        if use_nvenc
        else ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p"]
    )

    pre = max(0.0, src_start - 3.0)
    post = src_start - pre

    cmd_a = [
        FFMPEG_BIN, "-y", "-loglevel", "error",
        "-ss", f"{pre:.3f}", "-i", str(SRC_VIDEO),
        "-ss", f"{post:.3f}", "-t", f"{dur:.3f}",
        "-vf", "scale=3840:2160,fps=30,setsar=1",
        "-fps_mode", "cfr", "-r", "30",
        *v_codec,
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(audio_out),
    ]
    subprocess.run(cmd_a, check=True)

    cmd_m = [
        FFMPEG_BIN, "-y", "-loglevel", "error",
        "-i", str(audio_out), "-c:v", "copy", "-an",
        "-movflags", "+faststart",
        str(muted_out),
    ]
    subprocess.run(cmd_m, check=True)

    wav_path = None
    sp_start = None
    sp_end = None
    if is_live or amb_gain > 0.0:
        prefix = "live_" if is_live else "amb_"
        wav_path = LIVE_WAV_DIR / f"{prefix}clip_{idx:02d}_{slug}.wav"
        subprocess.run([
            FFMPEG_BIN, "-y", "-loglevel", "error",
            "-i", str(audio_out),
            "-vn", "-acodec", "pcm_s16le", "-ar", "48000", "-ac", "2",
            str(wav_path),
        ], check=True)
        if is_live and sp_a is not None and sp_b is not None:
            sp_start, sp_end = measure_speech_span(wav_path, sp_a, sp_b)

    print(
        f"  [CLIP {idx:02d}/16] {t0:5.1f}s->{t1:5.1f}s ({dur:4.1f}s) | src@{src_start:6.1f}s | {slug}"
        + (f" | LIVE speech {sp_start:.2f}s..{sp_end:.2f}s" if is_live else "")
    )
    return {
        "idx": idx,
        "t0": t0,
        "t1": t1,
        "dur": dur,
        "src_start": src_start,
        "is_live": is_live,
        "amb_gain": amb_gain,
        "sp_start": sp_start,
        "sp_end": sp_end,
        "slug": slug,
        "desc": desc,
        "muted_path": str(muted_out),
        "audio_path": str(audio_out),
        "wav_path": str(wav_path) if wav_path else None,
        "file_name": tag,
    }


def build_qa_sheet(manifest: list[dict]) -> None:
    tw, th = 320, 180
    rows = len(manifest)
    grid = Image.new("RGB", (3 * tw, rows * th), (8, 12, 18))
    draw = ImageDraw.Draw(grid)
    tmp_dir = WORK_DIR / "_tmp_qa"
    tmp_dir.mkdir(exist_ok=True)
    for r, c in enumerate(manifest):
        mp4 = pathlib.Path(c["muted_path"])
        dur = float(c["dur"])
        ts_list = [0.25, dur * 0.5, max(0.25, dur - 0.25)]
        for col, t in enumerate(ts_list):
            jpg = tmp_dir / f"c{c['idx']:02d}_{col}.jpg"
            subprocess.run([
                FFMPEG_BIN, "-y", "-loglevel", "error",
                "-ss", f"{t:.3f}", "-i", str(mp4),
                "-frames:v", "1", "-vf", f"scale={tw}:{th}", "-q:v", "4",
                str(jpg),
            ], check=True)
            if jpg.exists():
                im = Image.open(jpg).convert("RGB")
                grid.paste(im, (col * tw, r * th))
            if col == 0:
                draw.rectangle([4, r * th + 4, 310, r * th + 24], fill=(0, 0, 0))
                lbl = f"C{c['idx']:02d} [{c['t0']:.1f}-{c['t1']:.1f}s] {c['slug'][:22]}"
                draw.text((8, r * th + 8), lbl, fill=(255, 225, 65) if c["is_live"] else (60, 230, 255))
    shutil.rmtree(tmp_dir, ignore_errors=True)
    grid.save(QA_SHEET_PATH, quality=88)
    print(f"[QA SHEET OK] {QA_SHEET_PATH} ({QA_SHEET_PATH.stat().st_size} B)")


def main() -> None:
    CLIPS_MUTED_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    LIVE_WAV_DIR.mkdir(parents=True, exist_ok=True)
    assert SRC_VIDEO.is_file(), f"Source MP4 missing: {SRC_VIDEO}"

    total_dur = sum(round(it[2] - it[1], 3) for it in CLIPS_SPEC)
    assert abs(total_dur - TOTAL_SEC) < 0.01, f"Duration mismatch: {total_dur} != {TOTAL_SEC}"

    use_nvenc = detect_nvenc()
    print(f"=== Extracting {len(CLIPS_SPEC)} Native 4K UHD (3840x2160 @ 30fps CFR) Clips (NVENC={use_nvenc}, total={total_dur:.2f}s) ===")
    with ThreadPoolExecutor(max_workers=2) as pool:
        manifest = list(pool.map(lambda it: process_clip(it, use_nvenc), CLIPS_SPEC))
    manifest.sort(key=lambda x: x["idx"])
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {MANIFEST_PATH}")
    build_qa_sheet(manifest)


if __name__ == "__main__":
    main()
