# -*- coding: utf-8 -*-
"""
render_santa_overlays.py
========================
Renders all 9 custom S.A.N.T.A. v2.077 4K overlays from
preview_motion_graphics_santa_v2077_en.html into true 4K UHD (3840x2160 @ 30 fps)
QuickTime .MOV (PNG RGBA alpha channel) for Camtasia Track 3, plus a 9-overlay
contact sheet into KIT_CAMTASIA_TRAILER_SANTA_V2077_EN/03_ANIMACIONES_MOV/.
"""

from __future__ import annotations

import asyncio
import json
import pathlib
import shutil
import subprocess
import time

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
HTML_PATH = WORK_DIR / "preview_motion_graphics_santa_v2077_en.html"
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_SANTA_V2077_EN"
ANIMS_DIR = KIT_DIR / "03_ANIMACIONES_MOV"
PREVIEWS_DIR = ANIMS_DIR / "previews_png"
OVERLAYS_MANIFEST = WORK_DIR / "overlays_manifest.json"
FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"

CHROME_PATHS = [
    pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

SCENES_META = [
    {"idx": 0, "start_sec":  12.20, "duration":  7.3, "peak_t": 3.6, "mov_name": "anim_01_SEG_012_(0m12s)_HERO_SANTA_V2077_en.mov"},
    {"idx": 1, "start_sec":  19.80, "duration":  7.8, "peak_t": 3.8, "mov_name": "anim_02_SEG_020_(0m20s)_TOP_RICKY_GOYA_en.mov"},
    {"idx": 2, "start_sec":  35.20, "duration":  5.1, "peak_t": 2.5, "mov_name": "anim_03_SEG_035_(0m35s)_LT_NAUGHTY_LIST_en.mov"},
    {"idx": 3, "start_sec":  60.40, "duration":  6.6, "peak_t": 3.3, "mov_name": "anim_04_SEG_060_(1m00s)_CHAR_NICHOLAS_SANTA_en.mov"},
    {"idx": 4, "start_sec":  67.50, "duration":  7.9, "peak_t": 3.9, "mov_name": "anim_05_SEG_068_(1m08s)_ACT2A_ATM_SCAVS_en.mov"},
    {"idx": 5, "start_sec":  76.00, "duration":  9.4, "peak_t": 4.7, "mov_name": "anim_06_SEG_076_(1m16s)_ACT2BC_COMEDY_MACHINES_en.mov"},
    {"idx": 6, "start_sec":  86.00, "duration":  7.9, "peak_t": 3.9, "mov_name": "anim_07_SEG_086_(1m26s)_ACT3_RELAY_RAID_en.mov"},
    {"idx": 7, "start_sec": 106.00, "duration": 13.9, "peak_t": 7.0, "mov_name": "anim_08_SEG_106_(1m46s)_ACT4_3ENDINGS_COAL_en.mov"},
    {"idx": 8, "start_sec": 120.20, "duration":  9.8, "peak_t": 5.0, "mov_name": "anim_09_SEG_120_(2m00s)_FINALE_NEXUS_en.mov"},
]


def find_browser_exe() -> str | None:
    for p in CHROME_PATHS:
        if p.exists():
            return str(p)
    return None


async def render_single_scene(browser, scene: dict, fps: int = 30) -> str:
    idx = scene["idx"]
    dur = scene["duration"]
    peak_t = scene["peak_t"]
    mov_name = scene["mov_name"]
    total_frames = int(round(dur * fps))

    mov_path = ANIMS_DIR / mov_name
    png_preview = PREVIEWS_DIR / (mov_path.stem + "_preview.png")

    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=2,
    )
    page = await context.new_page()
    file_url = HTML_PATH.as_uri() + f"?export=1&scene={idx + 1}"
    await page.goto(file_url, wait_until="load")

    await page.evaluate(f"window.renderAtTime({idx}, {peak_t})")
    await page.screenshot(path=str(png_preview), type="png", omit_background=True)

    cmd = [
        FFMPEG_BIN, "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
        "-c:v", "png", "-compression_level", "1", "-pix_fmt", "rgba",
        str(mov_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    t0 = time.time()
    for fi in range(total_frames):
        t_sec = fi / float(fps)
        await page.evaluate(f"window.renderAtTime({idx}, {t_sec:.5f})")
        png_bytes = await page.screenshot(type="png", omit_background=True)
        proc.stdin.write(png_bytes)

    proc.stdin.close()
    ret = proc.wait()
    await context.close()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed on {mov_name} (rc={ret})")

    mb = mov_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] {mov_name} (4K 3840x2160, {total_frames} frames @ {fps}fps, {mb:.1f} MB in {time.time() - t0:.1f}s)")
    return str(png_preview)


def build_previews_contact_sheet(preview_paths: list[str]) -> None:
    tw, th = 640, 360
    cols = 3
    rows = (len(preview_paths) + cols - 1) // cols
    grid = Image.new("RGB", (cols * tw, rows * th), (7, 12, 18))
    draw = ImageDraw.Draw(grid)
    for i, pp in enumerate(sorted(preview_paths)):
        im = Image.open(pp).convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
        bg = Image.new("RGBA", (tw, th), (16, 22, 34, 255))
        comp = Image.alpha_composite(bg, im).convert("RGB")
        r, c = divmod(i, cols)
        x, y = c * tw, r * th
        grid.paste(comp, (x, y))
        draw.rectangle([x + 6, y + 6, x + 420, y + 28], fill=(7, 12, 18))
        draw.text((x + 12, y + 10), pathlib.Path(pp).stem.replace("_preview", ""), fill=(245, 184, 65))
    out_jpg = ANIMS_DIR / "previews_9_overlays_4k.jpg"
    grid.save(out_jpg, quality=90)
    print(f"[SHEET OK] {out_jpg}")


async def async_main(fps: int = 30, concurrency: int = 2) -> None:
    ANIMS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    exe = find_browser_exe()
    launch_kw = {"headless": True}
    if exe:
        launch_kw["executable_path"] = exe

    print(f"=== Rendering {len(SCENES_META)} Native 4K UHD (3840x2160 RGBA) Overlays ===")
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(**launch_kw)
        sem = asyncio.Semaphore(concurrency)

        async def _worker(sc: dict) -> str:
            async with sem:
                return await render_single_scene(browser, sc, fps=fps)

        preview_paths = await asyncio.gather(*[_worker(sc) for sc in SCENES_META])
        await browser.close()

    build_previews_contact_sheet(list(preview_paths))

    manifest = []
    for sc in SCENES_META:
        mov_p = ANIMS_DIR / sc["mov_name"]
        manifest.append({
            "idx": sc["idx"],
            "start_sec": sc["start_sec"],
            "end_sec": round(sc["start_sec"] + sc["duration"], 2),
            "duration": sc["duration"],
            "mov_path": str(mov_p),
            "mov_name": sc["mov_name"],
        })
    OVERLAYS_MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {OVERLAYS_MANIFEST}")


if __name__ == "__main__":
    asyncio.run(async_main(fps=30, concurrency=2))
