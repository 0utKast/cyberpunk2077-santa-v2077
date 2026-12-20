# -*- coding: utf-8 -*-
"""
stylize_full_comic.py — Extract unique 4K frames from the English S.A.N.T.A. v2.077
playthrough, stylize all panels via SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA
+ Character Bible locks, and build ALL 3 canonical continuity audit grids:
  - output/qa_audit_santa.jpg
  - output/qa_audit_ricky.jpg
  - output/qa_audit_barbara.jpg
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from PIL import Image, ImageDraw, ImageFont

COMIC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(COMIC_DIR))
from character_bible import compose_character_prompts  # noqa: E402
from comic_engine_v2 import LAYOUTS  # noqa: E402

P1_PATH = Path(r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-12-20 04-25-04-780.mp4")

STORYBOARD_PATH = COMIC_DIR / "comic_storyboard.json"
RAW_DIR = COMIC_DIR / "raw_frames"
PANELS_DIR = COMIC_DIR / "panels"
SHEETS_DIR = COMIC_DIR / "00_CHARACTER_SHEETS"
OUT_DIR = COMIC_DIR / "output"

BASE_MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
VAE_MODEL_ID = "madebyollin/sdxl-vae-fp16-fix"
CONTROLNET_ID = "diffusers/controlnet-canny-sdxl-1.0"
LORA_REPO_ID = "blink7630/graphic-novel-illustration"
LORA_WEIGHT_NAME = "Graphic_Novel_Illustration-000007.safetensors"

PRESETS = {
    "day_ink": {
        "style": "cyberpunk graphic novel ink panel, bold black lineart, vibrant cel shading, sunny neon plaza",
        "neg": "photorealistic photo, 3d CGI, HUD, subtitles, speech bubble, blurry, watermark",
        "strength": 0.40,
        "control": 0.74,
        "steps": 22,
        "guidance": 6.4,
        "canny": (85, 195),
        "lora": 0.85,
    },
    "night_ink": {
        "style": "cyberpunk graphic novel ink panel, bold black lineart, noir cel shading",
        "neg": "photorealistic photo, 3d CGI, HUD, subtitles, speech bubble, blurry, watermark",
        "strength": 0.42,
        "control": 0.72,
        "steps": 22,
        "guidance": 6.4,
        "canny": (85, 195),
        "lora": 0.85,
    },
    "dialogue_clean": {
        "style": "cyberpunk graphic novel ink panel, sharp black outlines, crisp comic colors",
        "neg": "photorealistic photo, 3d CGI, HUD, subtitles, speech bubble, blurry, deformed face",
        "strength": 0.35,
        "control": 0.80,
        "steps": 24,
        "guidance": 6.3,
        "canny": (90, 200),
        "lora": 0.84,
    },
    "action_high": {
        "style": "dynamic cyberpunk comic action panel, kinetic black ink lines, vibrant cel shading",
        "neg": "photorealistic screenshot, blurry motion smear, 3d HUD, watermark, speech bubble",
        "strength": 0.42,
        "control": 0.72,
        "steps": 22,
        "guidance": 6.6,
        "canny": (80, 190),
        "lora": 0.86,
    },
    "vista_wide": {
        "style": "cyberpunk graphic novel wide skyline panel, crisp ink silhouettes, rich atmospheric color",
        "neg": "photorealistic videogame screenshot, HUD compass, blurry skyline, text overlay",
        "strength": 0.41,
        "control": 0.75,
        "steps": 22,
        "guidance": 6.3,
        "canny": (85, 195),
        "lora": 0.82,
    },
    "cover_heroic": {
        "style": "iconic cyberpunk graphic novel cover art, bold hero ink linework, dramatic red gold neon contrast",
        "neg": "photorealistic screenshot, UI text, blurry figure, flat color, watermark",
        "strength": 0.39,
        "control": 0.77,
        "steps": 26,
        "guidance": 6.5,
        "canny": (85, 195),
        "lora": 0.85,
    },
}


def extract_all_raw_frames(sb: dict) -> dict[str, Path]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    unique_jobs: dict[str, float] = {}
    for page in sb["pages"]:
        for pan in page["panels"]:
            if pan.get("direct_sheet"):
                continue
            ts = float(pan["ts"])
            key = f"P1_{int(round(ts * 10)):05d}"
            unique_jobs[key] = ts

    paths: dict[str, Path] = {}
    extracted = 0
    for key, ts in sorted(unique_jobs.items()):
        out_jpg = RAW_DIR / f"{key}.jpg"
        paths[key] = out_jpg
        if out_jpg.is_file() and out_jpg.stat().st_size > 10000:
            continue
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(P1_PATH),
            "-frames:v", "1", "-q:v", "2", str(out_jpg),
        ], check=True)
        extracted += 1

    print(f"[extract] unique_raw_frames={len(unique_jobs)}, newly_extracted={extracted}, cached={len(unique_jobs) - extracted}")
    return paths


def build_raw_qa_sheet(sb: dict, paths: dict[str, Path]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for page in sb["pages"]:
        for pan in page["panels"]:
            if pan.get("direct_sheet"):
                continue
            ts = float(pan["ts"])
            key = f"P1_{int(round(ts * 10)):05d}"
            if key not in seen:
                seen.add(key)
                items.append((f"{pan['frame_id']} (@{ts:.0f}s)", paths[key]))

    cols, tw, th = 8, 240, 135
    rows = math.ceil(len(items) / cols)
    grid = Image.new("RGB", (cols * tw, rows * th), (10, 12, 18))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 11)
    except Exception:
        font = ImageFont.load_default()
    for i, (lbl, rp) in enumerate(items):
        r, c = divmod(i, cols)
        x0, y0 = c * tw, r * th
        with Image.open(rp) as im:
            grid.paste(im.convert("RGB").resize((tw, th), Image.Resampling.BILINEAR), (x0, y0))
        draw.rectangle([x0 + 2, y0 + 2, x0 + tw - 4, y0 + 18], fill=(0, 0, 0))
        draw.text((x0 + 5, y0 + 4), lbl[:34], fill=(252, 238, 10), font=font)
    qa_raw = OUT_DIR / "qa_raw_frames_check.jpg"
    grid.save(qa_raw, quality=88)
    print(f"[qa:raw] Saved {len(items)} raw frames sheet -> {qa_raw}")
    return qa_raw


def _fit_panel_to_box(im: Image.Image, w: int, h: int) -> Image.Image:
    sc = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (w, h), (16, 20, 28))
    bg.paste(res, ((w - nw) // 2, (h - nh) // 2))
    return bg


def build_character_audit_sheets(sb: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 18)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    for cid, sheet_name, title, accent in [
        ("santa", "char_santa.png", "AUDITORIA CANONICA — NICOLAS NOEL / S.A.N.T.A. v2.077", (255, 42, 75)),
        ("ricky", "char_ricky.png", "AUDITORIA CANONICA — RICKY «CHOLLOS» GOYA", (245, 184, 65)),
        ("barbara", "char_barbara.png", "AUDITORIA CANONICA — BARBARA CAT", (30, 230, 255)),
    ]:
        items: list[tuple[str, Path]] = []
        for pg in sb["pages"]:
            for idx, pan in enumerate(pg["panels"]):
                if pan.get("direct_sheet"):
                    continue
                if cid in pan.get("characters", []):
                    pjpg = PANELS_DIR / f"{pg['id']}_p{idx}.jpg"
                    if pjpg.exists():
                        items.append((f"{pg['id']}_p{idx} ({pan['frame_id']})", pjpg))

        cols, tw, th, hdr_h = 5, 360, 420, 48
        all_tiles = [("CANONICAL SHEET", SHEETS_DIR / sheet_name)] + items
        rows = math.ceil(len(all_tiles) / cols)
        grid = Image.new("RGB", (cols * tw, hdr_h + rows * th), (12, 16, 24))
        draw = ImageDraw.Draw(grid)
        draw.rectangle([0, 0, cols * tw, hdr_h], fill=(18, 24, 38))
        draw.text((14, 14), f"{title} ({len(items)} paneles auditados)", fill=accent, font=font)

        for i, (lbl, pp) in enumerate(all_tiles):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, hdr_h + r * th
            with Image.open(pp) as im:
                grid.paste(_fit_panel_to_box(im.convert("RGB"), tw - 8, th - 8), (x0 + 4, y0 + 4))
            draw.rectangle([x0 + 6, y0 + 6, x0 + min(tw - 12, 290), y0 + 28], fill=(0, 0, 0))
            draw.text((x0 + 10, y0 + 9), lbl[:34], fill=accent if i == 0 else (252, 238, 10), font=font_sm)

        out_p = OUT_DIR / f"qa_audit_{cid}.jpg"
        grid.save(out_p, quality=92)
        print(f"[audit:{cid}] {len(items)} panels -> {out_p}")


def stylize_all_panels(sb: dict, raw_paths: dict[str, Path], *, force: bool = False, only_panels: set[str] | None = None) -> None:
    import cv2
    import numpy as np
    import torch
    from diffusers import AutoencoderKL, ControlNetModel, StableDiffusionXLControlNetImg2ImgPipeline

    PANELS_DIR.mkdir(parents=True, exist_ok=True)

    def _lift(bgr: np.ndarray, gamma: float) -> np.ndarray:
        if abs(gamma - 1.0) < 0.01:
            return bgr
        inv = 1.0 / gamma
        lut = np.array([((i / 255.0) ** inv) * 255.0 for i in range(256)], dtype=np.uint8)
        return cv2.LUT(bgr, lut)

    def _crop(src_bgr: np.ndarray, cnorm: list[float], tw: int, th: int, anchor: list[float]) -> np.ndarray:
        h, w = src_bgr.shape[:2]
        x0 = max(0, min(w - 2, int(round(cnorm[0] * w))))
        y0 = max(0, min(h - 2, int(round(cnorm[1] * h))))
        x1 = max(x0 + 2, min(w, int(round(cnorm[2] * w))))
        y1 = max(y0 + 2, min(h, int(round(cnorm[3] * h))))
        roi = src_bgr[y0:y1, x0:x1]
        rw, rh = roi.shape[1], roi.shape[0]
        sar, dar = rw / rh, tw / th
        ax, ay = float(anchor[0]), float(anchor[1])
        if sar > dar:
            nw = max(2, int(round(rh * dar)))
            sx0 = max(0, min(rw - nw, int(round((rw - nw) * ax))))
            roi = roi[:, sx0 : sx0 + nw]
        elif sar < dar:
            nh = max(2, int(round(rw / dar)))
            sy0 = max(0, min(rh - nh, int(round((rh - nh) * ay))))
            roi = roi[sy0 : sy0 + nh, :]
        interp = cv2.INTER_AREA if (roi.shape[1] > tw or roi.shape[0] > th) else cv2.INTER_LANCZOS4
        return cv2.resize(roi, (tw, th), interpolation=interp)

    def _sdxl_dims(w: int, h: int, max_side: int = 1216) -> tuple[int, int]:
        sc = min(max_side / max(w, h), 1.0)
        sw = max(512, int(round((w * sc) / 8.0)) * 8)
        sh = max(512, int(round((h * sc) / 8.0)) * 8)
        while sw * sh > 1_120_000:
            sw = max(512, int(round((sw * 0.94) / 8.0)) * 8)
            sh = max(512, int(round((sh * 0.94) / 8.0)) * 8)
        return sw, sh

    def _canny(rgb_pil: Image.Image, lo: int, hi: int) -> Image.Image:
        gray = cv2.cvtColor(np.array(rgb_pil), cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), lo, hi)
        return Image.fromarray(np.stack([edges, edges, edges], axis=-1))

    jobs: list[dict] = []
    for pg in sb["pages"]:
        slots = LAYOUTS[pg["layout"]]
        for idx, (slot, pan) in enumerate(zip(slots, pg["panels"])):
            pname = f"{pg['id']}_p{idx}"
            out_jpg = PANELS_DIR / f"{pname}.jpg"
            if pan.get("direct_sheet"):
                if force or not out_jpg.exists() or (only_panels and pname in only_panels):
                    sh_im = Image.open(SHEETS_DIR / pan["direct_sheet"]).convert("RGB")
                    tw, th = int(round(slot["w"] * 2.5)), int(round(slot["h"] * 2.5))
                    sar, dar = sh_im.width / sh_im.height, tw / th
                    if sar > dar:
                        nw = int(round(sh_im.height * dar))
                        x0 = (sh_im.width - nw) // 2
                        sh_im = sh_im.crop((x0, 0, x0 + nw, sh_im.height))
                    elif sar < dar:
                        nh = int(round(sh_im.width / dar))
                        sh_im = sh_im.crop((0, 0, sh_im.width, nh))
                    sh_im.resize((tw, th), Image.Resampling.LANCZOS).save(out_jpg, format="JPEG", quality=94)
                    print(f"  [SHEET COPY] {out_jpg.name} <- {pan['direct_sheet']}")
                continue

            if only_panels:
                if pname in only_panels or pan["frame_id"] in only_panels:
                    jobs.append({"pname": pname, "slot": slot, "pan": pan, "out_jpg": out_jpg})
            elif force or not out_jpg.exists():
                jobs.append({"pname": pname, "slot": slot, "pan": pan, "out_jpg": out_jpg})

    if not jobs:
        print("[gpu] All panels already stylized.")
        return

    t0 = time.time()
    vae = AutoencoderKL.from_pretrained(VAE_MODEL_ID, torch_dtype=torch.float16)
    controlnet = ControlNetModel.from_pretrained(CONTROLNET_ID, torch_dtype=torch.float16)
    pipe = StableDiffusionXLControlNetImg2ImgPipeline.from_pretrained(
        BASE_MODEL_ID, vae=vae, controlnet=controlnet, torch_dtype=torch.float16, variant="fp16"
    )
    pipe.load_lora_weights(LORA_REPO_ID, weight_name=LORA_WEIGHT_NAME)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    print(f"[gpu] SDXL + ControlNet + Graphic Novel LoRA ready in {time.time() - t0:.1f}s | queue={len(jobs)}")

    t_start = time.time()
    for k, j in enumerate(jobs, start=1):
        pan = j["pan"]
        slot = j["slot"]
        key = f"P1_{int(round(float(pan['ts']) * 10)):05d}"
        bgr = cv2.imread(str(raw_paths[key]), cv2.IMREAD_COLOR)
        bgr = _lift(bgr, float(pan.get("gamma", 1.14)))

        tw = int(round(slot["w"] * 2.5))
        th = int(round(slot["h"] * 2.5))
        cropped = _crop(bgr, pan["crop"], tw, th, pan.get("anchor", [0.5, 0.35]))
        sw, sh = _sdxl_dims(tw, th)
        rgb_pil = Image.fromarray(cv2.cvtColor(cv2.resize(cropped, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))

        pr = PRESETS[pan.get("preset", "day_ink")]
        pos, neg = compose_character_prompts(pan["prompt_b"], pr["style"], pr["neg"], pan.get("characters"))
        canny = _canny(rgb_pil, *pr["canny"])

        strength = float(pan.get("strength", pr["strength"]))
        control = float(pan.get("control", pr["control"]))
        seed = int(pan.get("seed", 9100 + k * 31))
        gen = torch.Generator(device="cuda").manual_seed(seed)

        out_im = pipe(
            prompt=pos,
            negative_prompt=neg,
            image=rgb_pil,
            control_image=canny,
            strength=strength,
            controlnet_conditioning_scale=control,
            num_inference_steps=pr["steps"],
            guidance_scale=pr["guidance"],
            cross_attention_kwargs={"scale": pr["lora"]},
            generator=gen,
        ).images[0]
        out_im.resize((tw, th), Image.Resampling.LANCZOS).save(j["out_jpg"], format="JPEG", quality=93)

        if k % 8 == 0 or k == len(jobs):
            el = time.time() - t_start
            eta = (el / k) * (len(jobs) - k)
            print(f"  [PANEL {k:03d}/{len(jobs):03d}] {j['out_jpg'].name} | chars={pan.get('characters')} | elapsed={el:.0f}s | eta={eta:.0f}s", flush=True)

        if k % 30 == 0:
            gc.collect()
            torch.cuda.empty_cache()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract-only", action="store_true")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only-panels", nargs="*", default=None)
    args = ap.parse_args()

    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    if args.audit_only:
        build_character_audit_sheets(sb)
        return

    raw_paths = extract_all_raw_frames(sb)
    build_raw_qa_sheet(sb, raw_paths)
    if args.extract_only:
        return

    only_set = set(args.only_panels) if args.only_panels else None
    stylize_all_panels(sb, raw_paths, force=args.force, only_panels=only_set)
    build_character_audit_sheets(sb)


if __name__ == "__main__":
    main()
