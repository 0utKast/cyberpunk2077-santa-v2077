# -*- coding: utf-8 -*-
"""
4K Face-Locked Stabilized Holocall Video (.bk2) Builder for Ricky «Chollos» Goya (SantaV2077).

Extracts Ricky's talking window (t=4.60..17.60s) and calm silent listening window
(t=20.50..31.50s) from Bandicam capture (`Cyberpunk2077 2026-12-19 16-03-03-892.mp4`),
tracks his upper face at sub-pixel precision across 4K frames, smooth-locks a 1280x1280 bust
crop downscaled to 512x512, applies holo_cyan ping-pong grading, encodes via RAD Video
Tools, and patches REDengine 4 byte #3 (0x6A -> KB2j).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d

MOD_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "scripts"))
import build_cp2077_holocall_bk2 as bk2_pipe  # noqa: E402

SRC_VIDEO = Path(r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-12-19 16-03-03-892.mp4")
MOVIES_DIR = MOD_ROOT / "wolvenkit_src" / "archive" / "santa_v2077" / "movies"
OUT_TALK_BK2 = MOVIES_DIR / "santa_ricky_holocall.bk2"
OUT_IDLE_BK2 = MOVIES_DIR / "santa_ricky_holocall_idle.bk2"
QA_SHEET = Path(
    r"C:\Users\educa\.gemini\antigravity\brain\03498ff1-46e7-4909-a7b3-d8dc33cab006\scratch\ricky_bk2_qa.png"
)

TALK_RANGE = (6.00, 14.50)
IDLE_RANGE = (20.50, 31.50)
REF_TIME = 25.00

OUT_SIZE = 512
CROP_4K = 1280
TARGET_EYE_Y_FRAC = 0.39


def _subpixel_peak(res: np.ndarray, ix: int, iy: int) -> tuple[float, float]:
    h, w = res.shape
    dx = 0.0
    dy = 0.0
    if 0 < ix < w - 1:
        denom_x = float(res[iy, ix - 1] - 2.0 * res[iy, ix] + res[iy, ix + 1])
        if abs(denom_x) > 1e-6:
            dx = float(np.clip(0.5 * (res[iy, ix - 1] - res[iy, ix + 1]) / denom_x, -0.5, 0.5))
    if 0 < iy < h - 1:
        denom_y = float(res[iy - 1, ix] - 2.0 * res[iy, ix] + res[iy + 1, ix])
        if abs(denom_y) > 1e-6:
            dy = float(np.clip(0.5 * (res[iy - 1, ix] - res[iy + 1, ix]) / denom_y, -0.5, 0.5))
    return float(ix) + dx, float(iy) + dy


def _extract_stabilized_segment(
    cap: cv2.VideoCapture,
    fps: float,
    src_w: int,
    src_h: int,
    tmpl_half: np.ndarray,
    tx_h: int,
    ty_h: int,
    tw_h: int,
    th_h: int,
    t_start: float,
    t_end: float,
    label: str,
) -> list[np.ndarray]:
    f0 = int(round(t_start * fps))
    f1 = int(round(t_end * fps))
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    raw_frames: list[np.ndarray] = []
    centers_x: list[float] = []
    centers_y: list[float] = []
    corrs: list[float] = []

    sx0 = max(0, tx_h - 140)
    sy0 = max(0, ty_h - 90)
    sx1 = min(src_w // 2, tx_h + tw_h + 140)
    sy1 = min(src_h // 2, ty_h + th_h + 90)

    for _ in range(f0, f1 + 1):
        ok, bgr = cap.read()
        if not ok:
            break
        raw_frames.append(bgr)
        half_gray = cv2.cvtColor(
            cv2.resize(bgr, (src_w // 2, src_h // 2), interpolation=cv2.INTER_AREA),
            cv2.COLOR_BGR2GRAY,
        )
        search = half_gray[sy0:sy1, sx0:sx1]
        res = cv2.matchTemplate(search, tmpl_half, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        px, py = _subpixel_peak(res, int(max_loc[0]), int(max_loc[1]))
        cx_4k = (sx0 + px + tw_h * 0.5) * 2.0
        cy_4k = (sy0 + py + th_h * 0.5) * 2.0
        centers_x.append(cx_4k)
        centers_y.append(cy_4k)
        corrs.append(float(max_val))

    cx_arr = np.array(centers_x, dtype=np.float64)
    cy_arr = np.array(centers_y, dtype=np.float64)
    cx_smooth = gaussian_filter1d(cx_arr, sigma=1.8, mode="nearest")
    cy_smooth = gaussian_filter1d(cy_arr, sigma=1.8, mode="nearest")
    print(
        f"[{label}] frames={len(raw_frames)} ({len(raw_frames)/fps:.2f}s) | "
        f"raw_x=[{cx_arr.min():.1f}..{cx_arr.max():.1f}] raw_y=[{cy_arr.min():.1f}..{cy_arr.max():.1f}] | "
        f"min_corr={min(corrs):.3f}"
    )

    out_frames: list[np.ndarray] = []
    half_crop = CROP_4K * 0.5
    eye_y_offset = CROP_4K * TARGET_EYE_Y_FRAC
    for bgr, cx, cy in zip(raw_frames, cx_smooth, cy_smooth):
        x0 = float(np.clip(cx - half_crop, 0.0, float(src_w - CROP_4K)))
        y0 = float(np.clip(cy - eye_y_offset, 0.0, float(src_h - CROP_4K)))
        mat = np.array([[1.0, 0.0, -x0], [0.0, 1.0, -y0]], dtype=np.float32)
        cropped = cv2.warpAffine(bgr, mat, (CROP_4K, CROP_4K), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        resized = cv2.resize(cropped, (OUT_SIZE, OUT_SIZE), interpolation=cv2.INTER_AREA)
        out_frames.append(resized)
    return out_frames


def _write_graded_pingpong_mp4(ffmpeg_bin: str, frames: list[np.ndarray], out_mp4: Path, fps: float) -> None:
    with tempfile.TemporaryDirectory(prefix="santa_bk2_frames_") as tmp:
        raw_mp4 = Path(tmp) / "raw_512.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        vw = cv2.VideoWriter(str(raw_mp4), fourcc, fps, (OUT_SIZE, OUT_SIZE))
        if not vw.isOpened():
            raise RuntimeError("Failed to open VideoWriter")
        seq = frames + frames[-2:0:-1]
        for fr in seq:
            vw.write(fr)
        vw.release()

        holo_cyan_vf = ",".join([
            f"fps={int(round(fps))}",
            "eq=contrast=1.15:brightness=-0.02:saturation=0.88",
            "colorbalance=rs=-0.04:gs=0.03:bs=0.08:rm=-0.03:bm=0.07",
            "drawgrid=w=0:h=4:t=1:c=black@0.20",
            "vignette=PI/4.5",
            "format=yuv420p",
        ])
        cmd = [
            ffmpeg_bin,
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(raw_mp4),
            "-vf",
            holo_cyan_vf,
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "12",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)


def _measure_and_draw_qa(idle_mp4: Path, talk_mp4: Path, qa_path: Path) -> None:
    def sample_6(mp4: Path, prefix: str) -> tuple[list[Image.Image], list[np.ndarray]]:
        cap = cv2.VideoCapture(str(mp4))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        imgs: list[Image.Image] = []
        grays: list[np.ndarray] = []
        for k in range(6):
            fi = min(n - 1, int(round(k * (n - 1) / 5.0)))
            cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
            ok, bgr = cap.read()
            if not ok:
                continue
            grays.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY))
            im = Image.fromarray(cv2.cvtColor(cv2.resize(bgr, (256, 256)), cv2.COLOR_BGR2RGB))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 128, 22], fill=(0, 0, 0))
            d.text((5, 4), f"{prefix} f={fi}", fill=(0, 255, 220))
            imgs.append(im)
        cap.release()
        return imgs, grays

    idle_imgs, idle_g = sample_6(idle_mp4, "IDLE")
    talk_imgs, talk_g = sample_6(talk_mp4, "TALK")

    ref_patch = idle_g[0][155:235, 175:335]
    for tag, gs in (("IDLE", idle_g), ("TALK", talk_g)):
        for i, g in enumerate(gs):
            res = cv2.matchTemplate(g[125:265, 145:365], ref_patch, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(res)
            dx = (145 + ml[0]) - 175
            dy = (125 + ml[1]) - 155
            print(f"[QA SHIFT] {tag}[{i}] dx={dx:+d}px dy={dy:+d}px corr={mv:.3f}")

    sheet = Image.new("RGB", (6 * 256, 2 * 256), (12, 14, 18))
    for i, im in enumerate(idle_imgs):
        sheet.paste(im, (i * 256, 0))
    for i, im in enumerate(talk_imgs):
        sheet.paste(im, (i * 256, 256))
    qa_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(qa_path)
    print(f"[DONE] QA contact sheet -> {qa_path}")


def main() -> None:
    if not SRC_VIDEO.is_file():
        raise FileNotFoundError(f"Source 4K recording not found: {SRC_VIDEO}")
    ffmpeg_bin = bk2_pipe.find_ffmpeg()
    radvideo_bin = bk2_pipe.find_radvideo(None)
    if radvideo_bin is None:
        raise FileNotFoundError("radvideo64.exe not found")

    cap = cv2.VideoCapture(str(SRC_VIDEO))
    fps = cap.get(cv2.CAP_PROP_FPS)
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"[SRC] {SRC_VIDEO.name}: {src_w}x{src_h} @ {fps:.2f}fps")

    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(REF_TIME * fps)))
    ok, ref_bgr = cap.read()
    if not ok:
        raise RuntimeError("Could not read reference frame")
    ref_half_gray = cv2.cvtColor(
        cv2.resize(ref_bgr, (src_w // 2, src_h // 2), interpolation=cv2.INTER_AREA),
        cv2.COLOR_BGR2GRAY,
    )
    tx_h, ty_h, tw_h, th_h = 910, 330, 190, 95
    tmpl_half = ref_half_gray[ty_h : ty_h + th_h, tx_h : tx_h + tw_h].copy()

    talk_frames = _extract_stabilized_segment(
        cap, fps, src_w, src_h, tmpl_half, tx_h, ty_h, tw_h, th_h, TALK_RANGE[0], TALK_RANGE[1], "TALK"
    )
    idle_frames = _extract_stabilized_segment(
        cap, fps, src_w, src_h, tmpl_half, tx_h, ty_h, tw_h, th_h, IDLE_RANGE[0], IDLE_RANGE[1], "IDLE"
    )
    cap.release()

    MOVIES_DIR.mkdir(parents=True, exist_ok=True)
    talk_mp4 = QA_SHEET.parent / "santa_ricky_talk_prepared.mp4"
    idle_mp4 = QA_SHEET.parent / "santa_ricky_idle_prepared.mp4"

    _write_graded_pingpong_mp4(ffmpeg_bin, talk_frames, talk_mp4, fps)
    _write_graded_pingpong_mp4(ffmpeg_bin, idle_frames, idle_mp4, fps)

    hdr_talk = bk2_pipe.encode_and_patch_bk2(radvideo_bin, talk_mp4, OUT_TALK_BK2)
    hdr_idle = bk2_pipe.encode_and_patch_bk2(radvideo_bin, idle_mp4, OUT_IDLE_BK2)
    print(f"[BK2 TALK] {OUT_TALK_BK2} ({OUT_TALK_BK2.stat().st_size} B, header={hdr_talk})")
    print(f"[BK2 IDLE] {OUT_IDLE_BK2} ({OUT_IDLE_BK2.stat().st_size} B, header={hdr_idle})")

    _measure_and_draw_qa(idle_mp4, talk_mp4, QA_SHEET)


if __name__ == "__main__":
    main()
