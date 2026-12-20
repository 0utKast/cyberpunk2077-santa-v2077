# -*- coding: utf-8 -*-
"""
build_char_sheets.py — Extract canonical 4K reference crops from the complete
English S.A.N.T.A. v2.077 Bandicam playthrough and render 1024x1024 Graphic Novel
Character Sheets + visual QA side-by-side comparison grid.

Must run using tools/comic_ai_venv/Scripts/python.exe (local SDXL + ControlNet + LoRA).
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import torch
from diffusers import AutoencoderKL, ControlNetModel, StableDiffusionXLControlNetImg2ImgPipeline

COMIC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(COMIC_DIR))
from character_bible import CHARACTER_BIBLE, compose_character_prompts  # noqa: E402

SRC_VIDEO = Path(r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-12-20 04-25-04-780.mp4")

SHEETS_DIR = COMIC_DIR / "00_CHARACTER_SHEETS"
RAW_DIR = SHEETS_DIR / "raw"

BASE_MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
VAE_MODEL_ID = "madebyollin/sdxl-vae-fp16-fix"
CONTROLNET_ID = "diffusers/controlnet-canny-sdxl-1.0"
LORA_REPO_ID = "blink7630/graphic-novel-illustration"
LORA_WEIGHT_NAME = "Graphic_Novel_Illustration-000007.safetensors"

SHEET_SPECS = [
    {
        "id": "santa",
        "video": SRC_VIDEO,
        "ts": 478.0,
        "crop": [0.26, 0.04, 0.72, 0.84],
        "prompt": "cyberpunk Santa Claus in neon plaza, ink portrait",
        "strength": 0.33,
        "control": 0.84,
        "gamma": 1.15,
        "seed": 207701,
    },
    {
        "id": "ricky",
        "video": SRC_VIDEO,
        "ts": 254.0,
        "crop": [0.28, 0.04, 0.72, 0.82],
        "prompt": "anxious cyberpunk ad fixer in plaza, ink portrait",
        "strength": 0.32,
        "control": 0.85,
        "gamma": 1.24,
        "seed": 207702,
    },
    {
        "id": "barbara",
        "video": SRC_VIDEO,
        "ts": 982.0,
        "crop": [0.28, 0.06, 0.72, 0.82],
        "prompt": "medium portrait of cold corporate lawyer woman in courtyard, crisp ink portrait sheet",
        "strength": 0.36,
        "control": 0.80,
        "gamma": 1.14,
        "seed": 207703,
    },
    {
        "id": "v",
        "video": SRC_VIDEO,
        "ts": 1090.5,
        "crop": [0.37, 0.16, 0.62, 0.76],
        "prompt": "cyberpunk mercenary V portrait, dark studio backdrop",
        "strength": 0.32,
        "control": 0.85,
        "gamma": 1.22,
        "seed": 207704,
    },
]

STYLE_PREFIX = "cyberpunk graphic novel ink portrait, bold black lineart, cel shading"
STYLE_NEG = "photorealistic photo, 3d CGI, HUD, subtitles, speech bubble, blurry, deformed face, watermark"


def extract_frame_bgr(video_path: Path, ts: float) -> np.ndarray:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    tmp = RAW_DIR / f"_tmp_{int(round(ts * 10)):05d}.png"
    if not tmp.is_file():
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(video_path),
            "-frames:v", "1", str(tmp),
        ], check=True)
    bgr = cv2.imread(str(tmp), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed decoding {tmp}")
    return bgr


def lift_shadows(bgr: np.ndarray, gamma: float = 1.15) -> np.ndarray:
    if abs(gamma - 1.0) < 0.01:
        return bgr
    inv = 1.0 / gamma
    lut = np.array([((i / 255.0) ** inv) * 255.0 for i in range(256)], dtype=np.uint8)
    return cv2.LUT(bgr, lut)


def crop_square_1024(bgr: np.ndarray, crop_norm: list[float], gamma: float) -> Image.Image:
    h, w = bgr.shape[:2]
    x0 = max(0, int(round(crop_norm[0] * w)))
    y0 = max(0, int(round(crop_norm[1] * h)))
    x1 = min(w, int(round(crop_norm[2] * w)))
    y1 = min(h, int(round(crop_norm[3] * h)))
    roi = bgr[y0:y1, x0:x1]
    rw, rh = roi.shape[1], roi.shape[0]
    if rw > rh:
        dx = (rw - rh) // 2
        roi = roi[:, dx : dx + rh]
    elif rh > rw:
        dy = int((rh - rw) * 0.22)
        roi = roi[dy : dy + rw, :]
    roi = lift_shadows(roi, gamma=gamma)
    roi_1024 = cv2.resize(roi, (1024, 1024), interpolation=cv2.INTER_AREA)
    return Image.fromarray(cv2.cvtColor(roi_1024, cv2.COLOR_BGR2RGB))


def make_canny_pil(rgb_pil: Image.Image, low: int = 85, high: int = 195) -> Image.Image:
    gray = cv2.cvtColor(np.array(rgb_pil), cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), low, high)
    return Image.fromarray(np.stack([edges, edges, edges], axis=-1))


def main() -> None:
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    assert SRC_VIDEO.is_file(), f"Missing source MP4: {SRC_VIDEO}"

    print("=== Loading SDXL + ControlNet Canny + Graphic Novel LoRA (S.A.N.T.A. v2.077 Character Bible) ===")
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
    print(f"  [GPU] Pipeline ready in {time.time() - t0:.1f}s")

    pairs: list[tuple[dict, Path, Path]] = []
    for sp in SHEET_SPECS:
        cid = sp["id"]
        raw_out = RAW_DIR / f"raw_{cid}.png"
        sheet_out = SHEETS_DIR / f"char_{cid}.png"

        bgr = extract_frame_bgr(sp["video"], sp["ts"])
        raw_pil = crop_square_1024(bgr, sp["crop"], gamma=sp["gamma"])
        raw_pil.save(raw_out)

        canny_pil = make_canny_pil(raw_pil)
        pos, neg = compose_character_prompts(sp["prompt"], STYLE_PREFIX, STYLE_NEG, [cid])
        gen = torch.Generator(device="cuda").manual_seed(sp["seed"])
        out_img = pipe(
            prompt=pos,
            negative_prompt=neg,
            image=raw_pil,
            control_image=canny_pil,
            strength=sp["strength"],
            controlnet_conditioning_scale=sp["control"],
            num_inference_steps=26,
            guidance_scale=6.4,
            cross_attention_kwargs={"scale": 0.84},
            generator=gen,
        ).images[0]
        out_img.save(sheet_out)
        print(f"  [SHEET OK] {cid} -> {sheet_out.name}")
        pairs.append((sp, raw_out, sheet_out))

    # Build visual side-by-side QA contact sheet (Raw 4K crop vs Canonical Sheet)
    tile = 512
    cols = 2
    rows = len(pairs)
    hdr_h = 54
    grid = Image.new("RGB", (cols * tile, rows * (tile + hdr_h)), (10, 14, 22))
    draw = ImageDraw.Draw(grid)
    try:
        font_lg = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 20)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    for r, (sp, raw_p, sheet_p) in enumerate(pairs):
        cid = sp["id"]
        meta = CHARACTER_BIBLE[cid]
        y0 = r * (tile + hdr_h)
        draw.rectangle([0, y0, cols * tile, y0 + hdr_h], fill=(16, 24, 36))
        draw.text((16, y0 + 8), f"{meta['display_name'].upper()}  //  CANONICAL CHARACTER SHEET", fill=(252, 238, 10), font=font_lg)
        draw.text((16, y0 + 32), f"RAW 4K CROP (@ {sp['ts']}s)   vs   GRAPHIC NOVEL LORA SHEET", fill=(40, 227, 255), font=font_sm)
        grid.paste(Image.open(raw_p).convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS), (0, y0 + hdr_h))
        grid.paste(Image.open(sheet_p).convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS), (tile, y0 + hdr_h))

    qa_path = SHEETS_DIR / "qa_character_bible.jpg"
    grid.save(qa_path, quality=92)
    print(f"[OK] Saved Character Bible QA -> {qa_path}")


if __name__ == "__main__":
    main()
