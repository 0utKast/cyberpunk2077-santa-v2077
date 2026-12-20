# -*- coding: utf-8 -*-
"""
comic_engine_v2.py — Unified Classic Vector SVG Comic Engine & Bilingual PDF/CBZ Compiler.

Features:
  - Smooth 48-point super-ellipse (n=2.8) SVG classic comic globes with compact footprint (~28% smaller)
  - True dual-pass zero-seam vector rendering (globes + linked thought bridges + curved Bezier / lightning tails)
  - Intentional light classic comic paper (#f4f1e6) default + optional dark_paper (#0c0f17) dramatic thresholds
  - Full editorial chrome: front_cover, dossier_cast, act_opener, back_cover, diagonal action panels
  - Strict validation (--check-only): unique IDs, zero consecutive layouts, banned-timestamp guard, <35% balloon coverage check
  - Bilingual (ES + EN) PyMuPDF lossless PDF + CBZ + 10-page QA contact sheets exporter
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import math
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PAGE_W_PX = 794
PAGE_H_PX = 1191
COMIC_DIR = Path(__file__).resolve().parent

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

FONTS = {
    "Bangers": r"C:\Windows\Fonts\Bangers-Regular.ttf",
    "BebasNeue": r"C:\Windows\Fonts\BebasNeue-Regular.ttf",
    "Bahnschrift": r"C:\Windows\Fonts\bahnschrift.ttf",
    "AgencyBold": r"C:\Windows\Fonts\AGENCYB.TTF",
    "ConsolasBold": r"C:\Windows\Fonts\consolab.ttf",
}

BANNED_INTERVALS = {}

STYLE_PRESETS = {
    "A": {
        "name": "classic_pure",
        "label_es": "Estilo A — Cómic Clásico Puro",
        "label_en": "Style A — Pure Classic Comic",
        "speech_fill": "#fffef7",
        "speech_stroke": "#0a0b0e",
        "speech_stroke_w": 2.3,
        "speech_text": "#0a0b0e",
        "holo_fill": "#edfaff",
        "holo_stroke": "#0b2230",
        "holo_text": "#071824",
        "caption_fill": "#d7f2ff",
        "caption_warm": "#fff3bf",
        "caption_stroke": "#0a0b0e",
        "caption_text": "#0a0b0e",
        "halo_alpha": 0.0,
        "paper_bg": "#f4f1e6",
        "uppercase": True,
    },
    "B": {
        "name": "classic_cyber",
        "label_es": "Estilo B — Clásico + Acento Cyberpunk",
        "label_en": "Style B — Classic + Cyberpunk Accent",
        "speech_fill": "#fffef9",
        "speech_stroke": "#090b10",
        "speech_stroke_w": 2.2,
        "speech_text": "#090b10",
        "holo_fill": "rgba(9, 28, 44, 0.93)",
        "holo_stroke": "#28e3ff",
        "holo_text": "#d8faff",
        "caption_fill": "#fceb68",
        "caption_warm": "#ffe17d",
        "caption_stroke": "#090b10",
        "caption_text": "#090b10",
        "halo_alpha": 0.85,
        "paper_bg": "#f4f1e6",
        "uppercase": True,
    },
    "C": {
        "name": "modern_indie",
        "label_es": "Estilo C — Novela Gráfica Moderna",
        "label_en": "Style C — Modern Indie Graphic Novel",
        "speech_fill": "#ffffff",
        "speech_stroke": "#141821",
        "speech_stroke_w": 1.8,
        "speech_text": "#11151d",
        "holo_fill": "rgba(10, 20, 32, 0.90)",
        "holo_stroke": "#33e6ff",
        "holo_text": "#dffbff",
        "caption_fill": "rgba(11, 17, 28, 0.93)",
        "caption_warm": "rgba(28, 16, 12, 0.93)",
        "caption_stroke": "#28e3ff",
        "caption_text": "#f4f7fc",
        "halo_alpha": 0.45,
        "paper_bg": "#11141c",
        "uppercase": False,
    },
}

SPEAKER_ACCENTS = {
    "SANTA": "#ff2a4b",
    "S.A.N.T.A.": "#ff2a4b",
    "NICOLAS": "#f5b841",
    "NICOLÁS": "#f5b841",
    "NICHOLAS": "#f5b841",
    "RICKY": "#ff9436",
    "BARBARA": "#1ee6ff",
    "BÁRBARA": "#1ee6ff",
    "V": "#fcee0a",
    "VENDING": "#38f29c",
    "EXPENDEDORA": "#38f29c",
    "PA": "#ff5c8a",
    "ALTAVOZ": "#ff5c8a",
    "SYS": "#9eb3c9",
}

LAYOUTS: dict[str, list[dict]] = {
    "cover_full_bleed": [{"x": 0, "y": 0, "w": 794, "h": 1191, "bleed": True}],
    "dossier_cast": [
        {"x": 28, "y": 146, "w": 362, "h": 395},
        {"x": 404, "y": 146, "w": 362, "h": 395},
        {"x": 28, "y": 555, "w": 362, "h": 395},
        {"x": 404, "y": 555, "w": 362, "h": 395},
        {"x": 28, "y": 964, "w": 738, "h": 199},
    ],
    "splash_full": [{"x": 0, "y": 0, "w": 794, "h": 1191, "bleed": True}],
    "back_cover": [{"x": 0, "y": 0, "w": 794, "h": 1191, "bleed": True}],
    "chapter_opener_3": [
        {"x": 28, "y": 28, "w": 738, "h": 585},
        {"x": 28, "y": 625, "w": 363, "h": 538},
        {"x": 403, "y": 625, "w": 363, "h": 538},
    ],
    "cinema_widescreen_3": [
        {"x": 28, "y": 28, "w": 738, "h": 370},
        {"x": 28, "y": 410, "w": 738, "h": 371},
        {"x": 28, "y": 793, "w": 738, "h": 370},
    ],
    "dialogue_4_story": [
        {"x": 28, "y": 28, "w": 738, "h": 318},
        {"x": 28, "y": 358, "w": 376, "h": 420},
        {"x": 416, "y": 358, "w": 350, "h": 420},
        {"x": 28, "y": 790, "w": 738, "h": 373},
    ],
    "grid_4_classic": [
        {"x": 28, "y": 28, "w": 390, "h": 568},
        {"x": 430, "y": 28, "w": 336, "h": 568},
        {"x": 28, "y": 608, "w": 348, "h": 555},
        {"x": 388, "y": 608, "w": 378, "h": 555},
    ],
    "asymmetric_4_hero_left": [
        {"x": 28, "y": 28, "w": 432, "h": 735},
        {"x": 472, "y": 28, "w": 294, "h": 361},
        {"x": 472, "y": 401, "w": 294, "h": 362},
        {"x": 28, "y": 775, "w": 738, "h": 388},
    ],
    "asymmetric_4_hero_right": [
        {"x": 28, "y": 28, "w": 738, "h": 370},
        {"x": 28, "y": 410, "w": 300, "h": 370},
        {"x": 28, "y": 792, "w": 300, "h": 371},
        {"x": 340, "y": 410, "w": 426, "h": 753},
    ],
    "action_diagonal_4": [
        {"x": 28, "y": 28, "w": 738, "h": 355, "poly": [(28, 28), (766, 28), (766, 348), (28, 383)]},
        {"x": 28, "y": 376, "w": 397, "h": 404, "poly": [(28, 395), (425, 376), (345, 765), (28, 780)]},
        {"x": 359, "y": 360, "w": 407, "h": 404, "poly": [(439, 375), (766, 360), (766, 745), (359, 764)]},
        {"x": 28, "y": 757, "w": 738, "h": 406, "poly": [(28, 792), (766, 757), (766, 1163), (28, 1163)]},
    ],
    "dialogue_5_top_wide": [
        {"x": 28, "y": 28, "w": 738, "h": 365},
        {"x": 28, "y": 405, "w": 402, "h": 372},
        {"x": 442, "y": 405, "w": 324, "h": 372},
        {"x": 28, "y": 789, "w": 324, "h": 374},
        {"x": 364, "y": 789, "w": 402, "h": 374},
    ],
    "dialogue_5_mid_wide": [
        {"x": 28, "y": 28, "w": 363, "h": 370},
        {"x": 403, "y": 28, "w": 363, "h": 370},
        {"x": 28, "y": 410, "w": 738, "h": 371},
        {"x": 28, "y": 793, "w": 415, "h": 370},
        {"x": 455, "y": 793, "w": 311, "h": 370},
    ],
    "dialogue_5_bot_wide": [
        {"x": 28, "y": 28, "w": 420, "h": 360},
        {"x": 460, "y": 28, "w": 306, "h": 360},
        {"x": 28, "y": 400, "w": 330, "h": 360},
        {"x": 370, "y": 400, "w": 396, "h": 360},
        {"x": 28, "y": 772, "w": 738, "h": 391},
    ],
    "rapid_6_grid": [
        {"x": 28, "y": 28, "w": 390, "h": 370},
        {"x": 430, "y": 28, "w": 336, "h": 370},
        {"x": 28, "y": 410, "w": 316, "h": 371},
        {"x": 356, "y": 410, "w": 410, "h": 371},
        {"x": 28, "y": 793, "w": 363, "h": 370},
        {"x": 403, "y": 793, "w": 363, "h": 370},
    ],
}

_PIL_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _get_pil_font(size_px: int, mono: bool = False) -> ImageFont.FreeTypeFont:
    key = ("mono" if mono else "sans", size_px)
    f = _PIL_FONT_CACHE.get(key)
    if f is None:
        fpath = FONTS["ConsolasBold"] if (mono and Path(FONTS["ConsolasBold"]).exists()) else FONTS["Bahnschrift"]
        try:
            f = ImageFont.truetype(fpath, size_px)
        except Exception:
            f = ImageFont.load_default()
        _PIL_FONT_CACHE[key] = f
    return f


def _measure_text_block(text: str, font_px: int, max_text_w: float, mono: bool = False) -> tuple[list[str], float, float]:
    font = _get_pil_font(font_px, mono=mono)
    paragraphs = text.split("\n")
    lines: list[str] = []
    for para in paragraphs:
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = cur + " " + w
            tw = font.getlength(test) * 1.07
            if tw <= max_text_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)

    line_widths = [font.getlength(ln) * 1.09 for ln in lines]
    max_lw = max(line_widths) if line_widths else 40.0
    line_h = font_px * 1.24
    total_h = len(lines) * line_h
    return lines, max_lw, total_h


def _super_ellipse_path(cx: float, cy: float, rx: float, ry: float, exp_n: float = 2.8, steps: int = 48) -> str:
    """Smooth super-ellipse classic comic globe hugging wrapped text compactly."""
    pts: list[str] = []
    pwr = 2.0 / exp_n
    for i in range(steps):
        ang = (2.0 * math.pi * i) / steps
        c = math.cos(ang)
        s = math.sin(ang)
        px = cx + math.copysign(rx * (abs(c) ** pwr), c)
        py = cy + math.copysign(ry * (abs(s) ** pwr), s)
        pts.append(f"{px:.1f},{py:.1f}")
    return "M " + " L ".join(pts) + " Z"


def _serrated_oval_path(cx: float, cy: float, rx: float, ry: float, teeth: int = 24, spike: float = 8.5) -> str:
    pts: list[str] = []
    n = teeth * 2
    for i in range(n):
        ang = (2.0 * math.pi * i) / n
        if i % 2 == 0:
            arx = rx + spike
            ary = ry + spike * 0.85
        else:
            arx = rx + 1.0
            ary = ry + 1.0
        px = cx + arx * math.cos(ang)
        py = cy + ary * math.sin(ang)
        pts.append(f"{px:.1f},{py:.1f}")
    return "M " + " L ".join(pts) + " Z"


def _curved_tail_path(
    cx: float, cy: float, rx: float, ry: float, tx: float, ty: float, curve: float = 0.16, base_w: float = 9.0
) -> str:
    dx, dy = tx - cx, ty - cy
    dist = max(1.0, math.hypot(dx, dy))
    denom = max(0.01, math.hypot(dx / max(1.0, rx), dy / max(1.0, ry)))
    t_edge = 1.0 / denom
    ex = cx + dx * min(1.0, t_edge)
    ey = cy + dy * min(1.0, t_edge)
    bx = cx + dx * min(0.85, t_edge * 0.62)
    by = cy + dy * min(0.85, t_edge * 0.62)

    ux, uy = -dy / dist, dx / dist
    p1x, p1y = bx + ux * base_w, by + uy * base_w
    p2x, p2y = bx - ux * base_w, by - uy * base_w

    seg_len = max(1.0, math.hypot(tx - ex, ty - ey))
    bend = curve * seg_len
    mx = (ex + tx) * 0.5 + ux * bend
    my = (ey + ty) * 0.5 + uy * bend

    c1x, c1y = mx + ux * (base_w * 0.36), my + uy * (base_w * 0.36)
    c2x, c2y = mx - ux * (base_w * 0.26), my - uy * (base_w * 0.26)

    return (
        f"M {p1x:.1f},{p1y:.1f} "
        f"Q {c1x:.1f},{c1y:.1f} {tx:.1f},{ty:.1f} "
        f"Q {c2x:.1f},{c2y:.1f} {p2x:.1f},{p2y:.1f} Z"
    )


def _lightning_tail_path(cx: float, cy: float, rx: float, ry: float, tx: float, ty: float) -> str:
    dx, dy = tx - cx, ty - cy
    dist = max(1.0, math.hypot(dx, dy))
    denom = max(0.01, math.hypot(dx / max(1.0, rx), dy / max(1.0, ry)))
    t_edge = 1.0 / denom
    ex = cx + dx * min(0.95, t_edge * 0.72)
    ey = cy + dy * min(0.95, t_edge * 0.72)
    ux, uy = -dy / dist, dx / dist
    len_out = max(1.0, math.hypot(tx - ex, ty - ey))
    w1 = 8.5
    m1x = ex + (tx - ex) * 0.42 + ux * min(13.0, len_out * 0.15)
    m1y = ey + (ty - ey) * 0.42 + uy * min(13.0, len_out * 0.15)
    m2x = ex + (tx - ex) * 0.54 - ux * min(10.0, len_out * 0.12)
    m2y = ey + (ty - ey) * 0.54 - uy * min(10.0, len_out * 0.12)
    return (
        f"M {ex + ux * w1:.1f},{ey + uy * w1:.1f} "
        f"L {m1x + ux * 4.2:.1f},{m1y + uy * 4.2:.1f} "
        f"L {m2x + ux * 3.2:.1f},{m2y + uy * 3.2:.1f} "
        f"L {tx:.1f},{ty:.1f} "
        f"L {m2x - ux * 2.8:.1f},{m2y - uy * 2.8:.1f} "
        f"L {m1x - ux * 3.8:.1f},{m1y - uy * 3.8:.1f} "
        f"L {ex - ux * w1:.1f},{ey - uy * w1:.1f} Z"
    )


def _bridge_path(x1: float, y1: float, x2: float, y2: float, width: float = 8.0) -> str:
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    ux, uy = -dy / dist, dx / dist
    mx = (x1 + x2) * 0.5 + ux * min(7.0, dist * 0.08)
    my = (y1 + y2) * 0.5 + uy * min(7.0, dist * 0.08)
    pinch = 0.45
    return (
        f"M {x1 + ux * width:.1f},{y1 + uy * width:.1f} "
        f"Q {mx + ux * width * pinch:.1f},{my + uy * width * pinch:.1f} {x2 + ux * width:.1f},{y2 + uy * width:.1f} "
        f"L {x2 - ux * width:.1f},{y2 - uy * width:.1f} "
        f"Q {mx - ux * width * pinch:.1f},{my - uy * width * pinch:.1f} {x1 - ux * width:.1f},{y1 - uy * width:.1f} Z"
    )


def _compute_panel_balloon_geoms(balloons: list[dict], lang: str, style_key: str, pw: int, ph: int, sx: int, sy: int) -> list[dict]:
    st = STYLE_PRESETS[style_key]
    geom_list: list[dict] = []
    bleed_allow = 6.0 if style_key == "C" else 0.0

    for idx, b in enumerate(balloons):
        btype = b.get("type", "speech")
        raw_text = b["text"][lang]
        speaker = b.get("speaker", "").strip()
        accent = SPEAKER_ACCENTS.get(speaker.upper(), "#28e3ff")
        bx_n, by_n = float(b["pos"][0]), float(b["pos"][1])
        font_px = int(b.get("font_px", 10))
        max_w_n = float(b.get("max_w", 0.46))

        if btype in ("speech", "holo", "whisper", "blackwall"):
            disp_text = raw_text.upper() if (st["uppercase"] and btype == "speech") else raw_text
            is_mono = btype in ("holo", "blackwall")
            has_chip = bool(b.get("show_tag") or (btype in ("holo", "blackwall") and speaker))
            chip_h = 13.0 if has_chip else 0.0

            target_globe_w = min(pw - 14.0, max(98.0, max_w_n * pw))
            max_text_w = max(68.0, (target_globe_w - 18.0) / 1.24)
            lines, lw, th = _measure_text_block(disp_text, font_px, max_text_w, mono=is_mono)
            eff_lw = max(lw, 82.0 if has_chip else 38.0)
            eff_th = th + chip_h

            # Compact super-ellipse semi-axes (~28% smaller than standard ellipse while preserving airy padding)
            rx = min((pw - 12.0) * 0.5, max(40.0, (eff_lw * 0.5) * 1.24 + 9.0))
            ry = max(21.0, (eff_th * 0.5) * 1.24 + (10.0 if is_mono else 7.5))
            extra_margin = 9.0 if is_mono else 3.0

            cx = sx + bx_n * pw + rx
            cy = sy + by_n * ph + ry

            min_cx = max(rx + 6.0 + extra_margin, sx + rx + extra_margin - bleed_allow)
            max_cx = min(PAGE_W_PX - rx - 6.0 - extra_margin, sx + pw - rx - extra_margin + bleed_allow)
            min_cy = max(ry + 6.0 + extra_margin, sy + ry + extra_margin - bleed_allow)
            max_cy = min(PAGE_H_PX - ry - 6.0 - extra_margin, sy + ph - ry - extra_margin + bleed_allow)
            if min_cx <= max_cx:
                cx = max(min_cx, min(max_cx, cx))
            if min_cy <= max_cy:
                cy = max(min_cy, min(max_cy, cy))

            geom_list.append({
                "idx": idx,
                "b": b,
                "btype": btype,
                "disp_text": disp_text,
                "lines": lines,
                "lw": eff_lw,
                "th": eff_th,
                "has_chip": has_chip,
                "cx": cx,
                "cy": cy,
                "rx": rx,
                "ry": ry,
                "area": math.pi * rx * ry * 0.92,
                "accent": accent,
                "font_px": font_px,
            })
        elif btype in ("caption", "narration"):
            mw = float(b.get("max_w", 0.52)) * pw
            lines, lw, th = _measure_text_block(raw_text, font_px, mw - 18.0, mono=False)
            geom_list.append({
                "idx": idx,
                "b": b,
                "btype": btype,
                "disp_text": raw_text,
                "area": (lw + 18.0) * (th + 12.0),
                "accent": accent,
                "font_px": font_px,
            })
        else:
            geom_list.append({
                "idx": idx,
                "b": b,
                "btype": btype,
                "disp_text": raw_text,
                "area": 2400.0,
                "accent": accent,
                "font_px": font_px,
            })
    return geom_list


def validate_storyboard(storyboard: dict) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    pages = storyboard.get("pages", [])
    if not pages:
        return ["Storyboard has no 'pages'."]

    prev_layout = None
    seen_ids: set[str] = set()
    used_layouts: set[str] = set()
    total_panels = 0
    high_cov_panels = 0

    for idx, p in enumerate(pages, start=1):
        pid = p.get("id", f"<idx {idx}>")
        if pid in seen_ids:
            errors.append(f"Duplicate page id: {pid}")
        seen_ids.add(pid)

        layout = p.get("layout")
        if layout not in LAYOUTS:
            errors.append(f"{pid}: unknown layout '{layout}'")
            continue
        used_layouts.add(layout)

        if layout == prev_layout:
            errors.append(f"{pid}: repeats consecutive layout '{layout}'")
        prev_layout = layout

        slots = LAYOUTS[layout]
        panels = p.get("panels", [])
        if len(panels) != len(slots):
            errors.append(f"{pid}: layout '{layout}' expects {len(slots)} panels, got {len(panels)}")
            continue

        for j, (slot, panel) in enumerate(zip(slots, panels)):
            total_panels += 1
            if not panel.get("direct_sheet"):
                for req_key in ("frame_id", "ts", "crop", "prompt_b"):
                    if req_key not in panel:
                        errors.append(f"{pid} panel {j}: missing '{req_key}'")
                src = panel.get("source", "P1")
                ts = float(panel.get("ts", -1))
                for t0, t1 in BANNED_INTERVALS.get(src, []):
                    if t0 <= ts <= t1:
                        errors.append(f"{pid} panel {j}: banned timestamp {src}@{ts}s inside [{t0}..{t1}]")
                crop = panel.get("crop", [])
                if not (isinstance(crop, list) and len(crop) == 4):
                    errors.append(f"{pid} panel {j}: invalid crop {crop}")
                elif not (0.0 <= crop[0] < crop[2] <= 1.0 and 0.0 <= crop[1] < crop[3] <= 1.0):
                    errors.append(f"{pid} panel {j}: out-of-range crop {crop}")

            balloons = panel.get("balloons", [])
            for k, b in enumerate(balloons):
                btype = b.get("type", "speech")
                if btype not in ("speech", "holo", "blackwall", "caption", "narration", "sfx", "whisper"):
                    errors.append(f"{pid} p{j} b{k}: unknown balloon type '{btype}'")
                for lang in ("es", "en"):
                    if not b.get("text", {}).get(lang):
                        errors.append(f"{pid} p{j} b{k}: missing '{lang}' text")
                pos = b.get("pos", [])
                if not (isinstance(pos, list) and len(pos) == 2):
                    errors.append(f"{pid} p{j} b{k}: invalid pos {pos}")
                else:
                    bx, by = float(pos[0]), float(pos[1])
                    if bx < 0.0 or bx > 0.96 or by < 0.0 or by > 0.96:
                        errors.append(f"{pid} p{j} b{k}: pos out of safe 0..0.96 bounds: {pos}")

            if balloons:
                panel_area = float(slot["w"] * slot["h"])
                geoms = _compute_panel_balloon_geoms(balloons, "es", "B", slot["w"], slot["h"], slot["x"], slot["y"])
                cov = sum(g["area"] for g in geoms) / max(1.0, panel_area)
                if cov > 0.35:
                    high_cov_panels += 1
                    warnings.append(f"{pid} p{j} ({panel.get('frame_id')}): balloon coverage {cov*100:.1f}% > 35%")

    print(
        f"[validate] pages={len(pages)}, panels={total_panels}, "
        f"unique_layouts={len(used_layouts)}/{len(LAYOUTS)}, high_cov={high_cov_panels}, errors={len(errors)}"
    )
    for w in warnings[:15]:
        print("  [COV WARN]", w)
    return errors


def _render_panel_balloons(
    balloons: list[dict], lang: str, style_key: str, pw: int, ph: int, sx: int, sy: int
) -> str:
    st = STYLE_PRESETS[style_key]
    geom_list = _compute_panel_balloon_geoms(balloons, lang, style_key, pw, ph, sx, sy)
    computed_centers: dict[str, tuple[float, float]] = {
        g["b"].get("id", f"_b{g['idx']}"): (g["cx"], g["cy"])
        for g in geom_list if "cx" in g
    }

    svg_halos: list[str] = []
    svg_outlines: list[str] = []
    svg_fills: list[str] = []
    html_nodes: list[str] = []

    for g in geom_list:
        b = g["b"]
        btype = g["btype"]
        if btype in ("speech", "holo", "whisper", "blackwall"):
            cx, cy, rx, ry = g["cx"], g["cy"], g["rx"], g["ry"]
            accent = g["accent"]

            if btype == "holo":
                fill_col, stroke_col, text_col, sw, dash = st["holo_fill"], st["holo_stroke"], st["holo_text"], 1.9, ""
                path_d = _serrated_oval_path(cx, cy, rx, ry, teeth=24, spike=8.0)
            elif btype == "blackwall":
                fill_col, stroke_col, text_col, sw, dash = "#1a0409", "#ff2244", "#ffe0e6", 2.2, ""
                path_d = _serrated_oval_path(cx, cy, rx, ry, teeth=22, spike=9.5)
            else:
                fill_col = "#f1f6fc" if btype == "whisper" else st["speech_fill"]
                stroke_col = "#56687d" if btype == "whisper" else st["speech_stroke"]
                text_col = "#1c2838" if btype == "whisper" else st["speech_text"]
                sw = st["speech_stroke_w"]
                dash = ' stroke-dasharray="5,3"' if btype == "whisper" else ""
                path_d = _super_ellipse_path(cx, cy, rx, ry, exp_n=2.8)

            tail_d = ""
            tail = b.get("tail")
            if tail and len(tail) == 2:
                tx = sx + float(tail[0]) * pw
                ty = sy + float(tail[1]) * ph
                if btype in ("holo", "blackwall"):
                    tail_d = _lightning_tail_path(cx, cy, rx, ry, tx, ty)
                else:
                    tail_d = _curved_tail_path(cx, cy, rx, ry, tx, ty, curve=float(b.get("curve", 0.16)))

            bridge_d = ""
            link_id = b.get("link_to")
            if link_id and link_id in computed_centers:
                lcx, lcy = computed_centers[link_id]
                bridge_d = _bridge_path(cx, cy, lcx, lcy, width=8.0)

            if st["halo_alpha"] > 0 and btype == "speech":
                halo_sw = sw * 2.0 + 3.6
                svg_halos.append(
                    f'<path d="{path_d}" fill="none" stroke="{accent}" stroke-width="{halo_sw:.1f}" stroke-linejoin="round" stroke-opacity="0.45"/>'
                )
                if tail_d:
                    svg_halos.append(
                        f'<path d="{tail_d}" fill="none" stroke="{accent}" stroke-width="{halo_sw:.1f}" stroke-linejoin="round" stroke-opacity="0.45"/>'
                    )
                if bridge_d:
                    svg_halos.append(
                        f'<path d="{bridge_d}" fill="none" stroke="{accent}" stroke-width="{halo_sw:.1f}" stroke-linejoin="round" stroke-opacity="0.45"/>'
                    )

            svg_outlines.append(
                f'<path d="{path_d}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw * 2.0:.1f}" stroke-linejoin="round"{dash}/>'
            )
            if tail_d:
                svg_outlines.append(
                    f'<path d="{tail_d}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw * 2.0:.1f}" stroke-linejoin="round"/>'
                )
            if bridge_d:
                svg_outlines.append(
                    f'<path d="{bridge_d}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw * 2.0:.1f}" stroke-linejoin="round"/>'
                )

            svg_fills.append(f'<path d="{path_d}" fill="{fill_col}" stroke="none"/>')
            if tail_d:
                svg_fills.append(f'<path d="{tail_d}" fill="{fill_col}" stroke="none"/>')
            if bridge_d:
                svg_fills.append(f'<path d="{bridge_d}" fill="{fill_col}" stroke="none"/>')

            box_w = max(84.0, g["lw"] + 12.0)
            box_h = max(22.0, g["th"] + 2.0)
            t_left = cx - box_w * 0.5
            t_top = cy - box_h * 0.5 - (2.0 if g["has_chip"] else 1.0)
            esc_lines = "<br>".join(html.escape(ln) for ln in g["lines"])

            spk_chip = ""
            if g["has_chip"]:
                spk = html.escape(b.get("speaker", "").upper())
                if style_key == "A":
                    spk_chip = f'<div class="radio-kicker">[COMMS · {spk}]</div>'
                else:
                    col_chip = "#ff5c77" if btype == "blackwall" else accent
                    spk_chip = f'<div class="radio-kicker" style="color:{col_chip};">&#9679; {spk}</div>'

            font_fam = "'ConsolasBold', 'Bahnschrift', monospace" if btype in ("holo", "blackwall") else "'Bahnschrift', sans-serif"
            font_wt = "700" if btype in ("holo", "blackwall") else "600"
            italic_css = "font-style:italic;" if btype == "whisper" else ""
            html_nodes.append(
                f'<div class="svg-text-box" style="left:{t_left:.1f}px;top:{t_top:.1f}px;'
                f'width:{box_w:.1f}px;color:{text_col};font-family:{font_fam};font-weight:{font_wt};'
                f'font-size:{g["font_px"]}px;{italic_css}">{spk_chip}{esc_lines}</div>'
            )

        elif btype in ("caption", "narration"):
            bx = sx + float(b["pos"][0]) * pw
            by = sy + float(b["pos"][1]) * ph
            mw = min(pw - 14.0, float(b.get("max_w", 0.52)) * pw)
            is_warm = b.get("tone") == "warm"
            is_red = b.get("tone") == "blackwall"
            bg = "#1e070c" if is_red else (st["caption_warm"] if is_warm else st["caption_fill"])
            border = "#ff2244" if is_red else st["caption_stroke"]
            fg = "#ffdde3" if is_red else st["caption_text"]
            txt = html.escape(b["text"][lang]).replace("\n", "<br>")
            left_stripe = "border-left:4px solid #28e3ff;" if (style_key == "C" and not is_red) else ""
            shadow = "2.5px 2.5px 0 #0a0b0e" if style_key != "C" else "0 4px 12px rgba(0,0,0,0.65)"
            html_nodes.append(
                f'<div class="caption-box" style="left:{bx:.1f}px;top:{by:.1f}px;max-width:{mw:.1f}px;'
                f'background:{bg};color:{fg};border:2px solid {border};{left_stripe}box-shadow:{shadow};'
                f'font-size:{g["font_px"]}px;">{txt}</div>'
            )

        elif btype == "sfx":
            bx = sx + float(b["pos"][0]) * pw
            by = sy + float(b["pos"][1]) * ph
            rot = b.get("rot", -7)
            col = b.get("color", "#ffea3b")
            txt = html.escape(b["text"][lang])
            html_nodes.append(
                f'<div class="sfx-box" style="left:{bx:.1f}px;top:{by:.1f}px;color:{col};'
                f'font-size:{g["font_px"]}px;transform:rotate({rot}deg);">{txt}</div>'
            )

    svg_block = ""
    if svg_halos or svg_outlines or svg_fills:
        svg_block = (
            f'<svg class="balloons-svg" width="{PAGE_W_PX}" height="{PAGE_H_PX}" '
            f'viewBox="0 0 {PAGE_W_PX} {PAGE_H_PX}">'
            f'<g filter="url(#inkDropShadow)">{"".join(svg_halos)}{"".join(svg_outlines)}</g>'
            f'{"".join(svg_fills)}'
            f'</svg>'
        )
    return svg_block + "".join(html_nodes)


def _render_cover_chrome(page: dict, lang: str) -> str:
    chrome = page.get("chrome", {})
    if not chrome:
        return ""
    kind = chrome.get("kind", "")
    if kind == "front_cover":
        series = html.escape(chrome["series"][lang])
        title = html.escape(chrome["title"][lang])
        subtitle = html.escape(chrome["subtitle"][lang])
        issue = html.escape(chrome["issue"][lang])
        tagline = html.escape(chrome["tagline"][lang])
        badge = html.escape(chrome.get("badge", {}).get(lang, "CYBERPUNK 2077 BASE GAME 2.x • 7 EPISODES"))
        return f"""
        <div class="cover-top-grad"></div>
        <div class="cover-header">
          <div class="cover-issue">{issue}</div>
          <div class="cover-series">{series}</div>
          <div class="cover-title">{title}</div>
          <div class="cover-subtitle">{subtitle}</div>
        </div>
        <div class="cover-bottom-grad"></div>
        <div class="cover-footer">
          <div class="cover-tagline">{tagline}</div>
          <div class="cover-badge">{badge}</div>
        </div>
        """
    if kind == "dossier_header":
        heading = html.escape(chrome["heading"][lang])
        sub = html.escape(chrome["subheading"][lang])
        labels = chrome.get("card_labels", [])
        cards_html = ""
        slots = LAYOUTS["dossier_cast"]
        for i, lbl in enumerate(labels[:4]):
            s = slots[i]
            name = html.escape(lbl["name"])
            role = html.escape(lbl["role"][lang])
            cards_html += (
                f'<div class="dossier-label" style="left:{s["x"]+8}px;top:{s["y"]+s["h"]-48}px;width:{s["w"]-16}px;">'
                f'<div class="dl-name">{name}</div>'
                f'<div class="dl-role">{role}</div></div>'
            )
        return f"""
        <div class="dossier-banner">
          <div class="db-kicker">NIGHT CITY DATA-FILE // KRINGLEOS v2.077 // THE GLEN</div>
          <div class="db-title">{heading}</div>
          <div class="db-sub">{sub}</div>
        </div>
        {cards_html}
        """
    if kind == "act_opener":
        act_num = html.escape(chrome["act"][lang])
        act_title = html.escape(chrome["title"][lang])
        act_loc = html.escape(chrome["location"][lang])
        return f"""
        <div class="act-banner">
          <div class="act-kicker">{act_num} &bull; {act_loc}</div>
          <div class="act-title">{act_title}</div>
        </div>
        """
    if kind == "back_cover":
        title = html.escape(chrome["title"][lang])
        blurb = html.escape(chrome["blurb"][lang]).replace("\n", "<br>")
        credits = html.escape(chrome["credits"][lang]).replace("\n", "<br>")
        footer_right = html.escape(chrome.get("issue_tag", {}).get(lang, "ARCHIVE #03 • 24 PAGES"))
        return f"""
        <div class="back-scrim"></div>
        <div class="back-card">
          <div>
            <div class="back-kicker">KRINGLEOS v2.077 &bull; NIGHT CITY CHRONICLES</div>
            <div class="back-title">{title}</div>
          </div>
          <div class="back-blurb">{blurb}</div>
          <div class="back-credits">{credits}</div>
          <div class="back-barcode">
            <span>100% OPEN PERMISSIONS</span>
            <span>{footer_right}</span>
          </div>
        </div>
        """
    return ""


def _font_css() -> str:
    rules = []
    for fam, fpath in FONTS.items():
        if Path(fpath).exists():
            uri = Path(fpath).as_uri()
            rules.append(f"@font-face {{ font-family: '{fam}'; src: url('{uri}'); }}")
    return "\n".join(rules)


def _img_src(path: Path, embed_b64: bool) -> str:
    if not embed_b64:
        return path.resolve().as_uri()
    raw = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
    return f"data:image/{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def full_css(style_key: str) -> str:
    st = STYLE_PRESETS[style_key]
    return f"""
{_font_css()}
@page {{ size: {PAGE_W_PX}px {PAGE_H_PX}px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  background: {st["paper_bg"]};
  font-family: 'Bahnschrift', 'Segoe UI', sans-serif;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.comic-page {{
  position: relative;
  width: {PAGE_W_PX}px;
  height: {PAGE_H_PX}px;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
}}
.comic-page:last-child {{ page-break-after: auto; break-after: auto; }}
.page-paper {{ background: {st["paper_bg"]}; }}
.page-dark {{ background: #0c0f17; }}
.panel-frame {{
  position: absolute;
  border: 3px solid #090a0f;
  background: #0e1017;
  overflow: hidden;
  box-shadow: 2px 2px 0 rgba(0,0,0,0.22);
}}
.page-dark .panel-frame {{
  border: 3px solid #1e283b;
  box-shadow: 0 0 12px rgba(40,227,255,0.12);
}}
.panel-bleed {{
  position: absolute;
  border: none;
  background: #090a0f;
  overflow: hidden;
}}
.panel-poly-wrap {{
  position: absolute;
  overflow: visible;
}}
.poly-border {{
  position: absolute;
  left: 0; top: 0;
  pointer-events: none;
  z-index: 4;
}}
.balloons-svg {{
  position: absolute;
  left: 0; top: 0;
  width: {PAGE_W_PX}px;
  height: {PAGE_H_PX}px;
  pointer-events: none;
  z-index: 15;
}}
.svg-text-box {{
  position: absolute;
  z-index: 16;
  text-align: center;
  line-height: 1.22;
  letter-spacing: 0.15px;
  pointer-events: none;
}}
.radio-kicker {{
  font-family: 'ConsolasBold', monospace;
  font-size: 8.2px;
  letter-spacing: 0.9px;
  margin-bottom: 1.5px;
  opacity: 0.94;
}}
.caption-box {{
  position: absolute;
  z-index: 17;
  padding: 4px 8px 5px;
  font-family: 'Bahnschrift', sans-serif;
  font-weight: 700;
  line-height: 1.20;
  border-radius: 2px;
}}
.sfx-box {{
  position: absolute;
  z-index: 18;
  font-family: 'Bangers', 'BebasNeue', sans-serif;
  font-weight: 900;
  letter-spacing: 1.5px;
  text-shadow: -2px -2px 0 #090a0f, 2px -2px 0 #090a0f, -2px 2px 0 #090a0f, 2px 2px 0 #090a0f, 4px 4px 0 #e61938;
}}
.page-footer {{
  position: absolute;
  left: 28px; right: 28px; bottom: 5px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: 'AgencyBold', 'Bahnschrift', sans-serif;
  font-size: 10px;
  letter-spacing: 1.2px;
  color: #3a404f;
  z-index: 20;
}}
.page-dark .page-footer {{ color: #9ea8bd; }}
.pf-num {{
  background: #0d0f14;
  color: #fcee0a;
  padding: 1px 7px;
  font-weight: 800;
  border-radius: 2px;
}}
/* Cover Chrome */
.cover-top-grad {{
  position: absolute; left: 0; top: 0; width: 100%; height: 345px;
  background: linear-gradient(180deg, rgba(6,8,14,0.92) 0%, rgba(6,8,14,0.65) 58%, rgba(6,8,14,0) 100%);
  z-index: 12;
}}
.cover-bottom-grad {{
  position: absolute; left: 0; bottom: 0; width: 100%; height: 220px;
  background: linear-gradient(0deg, rgba(6,8,14,0.94) 0%, rgba(6,8,14,0.60) 58%, rgba(6,8,14,0) 100%);
  z-index: 12;
}}
.cover-header {{ position: absolute; left: 32px; right: 32px; top: 28px; z-index: 18; }}
.cover-issue {{
  display: inline-block;
  background: #28e3ff; color: #080b10;
  font-family: 'AgencyBold', sans-serif;
  font-size: 13px; font-weight: 900; letter-spacing: 1.5px;
  padding: 3px 10px; border: 2px solid #090a0f;
  margin-bottom: 10px;
}}
.cover-series {{
  font-family: 'AgencyBold', sans-serif;
  font-size: 18px; letter-spacing: 4px;
  color: #f5b841; text-shadow: 0 2px 6px rgba(0,0,0,0.9);
}}
.cover-title {{
  font-family: 'Bangers', 'BebasNeue', sans-serif;
  font-size: 70px; line-height: 0.94; letter-spacing: 2px;
  color: #fcee0a;
  text-shadow: 4px 4px 0 #090a0f, -2px -2px 0 #090a0f, 0 0 22px rgba(40,227,255,0.35);
  margin-top: 2px;
}}
.cover-subtitle {{
  font-family: 'BebasNeue', 'AgencyBold', sans-serif;
  font-size: 26px; letter-spacing: 2.5px;
  color: #ffffff;
  text-shadow: 2px 2px 0 #090a0f;
  margin-top: 4px;
}}
.cover-footer {{ position: absolute; left: 32px; right: 32px; bottom: 26px; z-index: 18; }}
.cover-tagline {{
  font-family: 'Bahnschrift', sans-serif;
  font-size: 15.5px; font-weight: 700;
  color: #f4f6fc;
  background: rgba(9,11,17,0.84);
  border-left: 5px solid #28e3ff;
  padding: 8px 14px;
  margin-bottom: 10px;
}}
.cover-badge {{
  font-family: 'ConsolasBold', monospace;
  font-size: 11px; letter-spacing: 1.5px; color: #a9b4c9;
}}
/* Dossier Chrome */
.dossier-banner {{
  position: absolute; left: 28px; top: 28px; width: 738px; height: 106px;
  background: #0d1017; color: #f6f4ec;
  border: 3px solid #090a0f;
  border-left: 10px solid #28e3ff;
  padding: 12px 18px;
  z-index: 18;
}}
.db-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 11px; color: #28e3ff; letter-spacing: 1.8px; }}
.db-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 40px; letter-spacing: 1.5px; color: #fcee0a; line-height: 1.05; }}
.db-sub {{ font-size: 13px; color: #d6deec; font-weight: 600; }}
.dossier-label {{
  position: absolute; z-index: 18;
  background: rgba(11, 13, 19, 0.90);
  border: 1.5px solid #28e3ff;
  padding: 5px 8px; color: #f4f7fc;
}}
.dl-name {{ font-family: 'BebasNeue', sans-serif; font-size: 17px; letter-spacing: 1px; color: #fcee0a; line-height: 1.0; }}
.dl-role {{ font-size: 10.5px; color: #cde8ff; font-weight: 600; }}
/* Act Opener Banner */
.act-banner {{
  position: absolute; left: 40px; top: 40px; z-index: 18;
  background: rgba(10, 12, 18, 0.92);
  border: 2.2px solid #fcee0a;
  border-left: 8px solid #28e3ff;
  padding: 8px 15px;
  box-shadow: 4px 4px 0 #090a0f;
}}
.act-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 10px; color: #28e3ff; letter-spacing: 1.5px; }}
.act-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 32px; letter-spacing: 1.2px; color: #fcee0a; line-height: 1.05; }}
/* Back Cover Chrome */
.back-scrim {{
  position: absolute; inset: 0;
  background: linear-gradient(180deg, rgba(8,10,16,0.72) 0%, rgba(8,10,16,0.88) 55%, rgba(8,10,16,0.95) 100%);
  z-index: 12;
}}
.back-card {{
  position: absolute; left: 58px; right: 58px; top: 170px; bottom: 84px; z-index: 18;
  display: flex; flex-direction: column; justify-content: space-between;
  background: rgba(13, 16, 24, 0.88);
  border: 3px solid #28e3ff;
  padding: 36px 34px;
  box-shadow: 8px 8px 0 rgba(0,0,0,0.7);
}}
.back-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 12px; color: #28e3ff; letter-spacing: 2px; margin-bottom: 8px; }}
.back-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 46px; color: #fcee0a; line-height: 1.05; margin-bottom: 18px; }}
.back-blurb {{ font-size: 15.5px; line-height: 1.52; color: #eef2fa; border-left: 4px solid #ff2244; padding-left: 16px; }}
.back-credits {{ font-family: 'ConsolasBold', monospace; font-size: 11.5px; line-height: 1.5; color: #b7c3d8; border-top: 1px solid #303a50; padding-top: 16px; }}
.back-barcode {{
  display: flex; justify-content: space-between;
  background: #fcee0a; color: #090a0f;
  font-family: 'AgencyBold', sans-serif; font-size: 12px; font-weight: 800;
  letter-spacing: 1.5px; padding: 6px 12px;
}}
"""


def render_page_html(page: dict, lang: str, style_key: str, panels_dir: Path, embed_b64: bool) -> str:
    layout_name = page["layout"]
    slots = LAYOUTS[layout_name]
    is_bleed = any(s.get("bleed") for s in slots)
    is_dark = bool(is_bleed or page.get("dark_paper") or style_key == "C")
    bg_class = "page-dark" if is_dark else "page-paper"

    layers: list[str] = []
    balloon_layers: list[str] = []

    for idx, (slot, panel) in enumerate(zip(slots, page["panels"])):
        img_path = panels_dir / f"{page['id']}_p{idx}.jpg"
        if not img_path.exists():
            raise FileNotFoundError(f"Missing rendered panel: {img_path}")
        src = _img_src(img_path, embed_b64)
        sx, sy, sw, sh = slot["x"], slot["y"], slot["w"], slot["h"]

        if "poly" in slot:
            pts_pct = ", ".join(
                f"{((px - sx) / sw) * 100:.2f}% {((py - sy) / sh) * 100:.2f}%"
                for px, py in slot["poly"]
            )
            pts_svg = " ".join(f"{px - sx},{py - sy}" for px, py in slot["poly"])
            layers.append(
                f'<div class="panel-poly-wrap" style="left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px;">'
                f'<img src="{src}" style="clip-path:polygon({pts_pct});width:100%;height:100%;object-fit:cover;display:block;"/>'
                f'<svg class="poly-border" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}">'
                f'<polygon points="{pts_svg}" fill="none" stroke="#090a0f" stroke-width="3.5" stroke-linejoin="miter"/></svg>'
                f'</div>'
            )
        else:
            border_cls = "panel-bleed" if slot.get("bleed") else "panel-frame"
            layers.append(
                f'<div class="{border_cls}" style="left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px;">'
                f'<img src="{src}" style="width:100%;height:100%;object-fit:cover;display:block;"/>'
                f'</div>'
            )

        if panel.get("balloons"):
            balloon_layers.append(_render_panel_balloons(panel["balloons"], lang, style_key, sw, sh, sx, sy))

    chrome_html = _render_cover_chrome(page, lang)
    pnum = page.get("page_num")
    footer_html = ""
    if pnum and not page.get("hide_page_num"):
        head = html.escape(page.get("running_head", {}).get(lang, "THE NETRUNNER'S CREED"))
        footer_html = (
            f'<div class="page-footer">'
            f'<span>{head}</span>'
            f'<span class="pf-num">{pnum:02d}</span>'
            f'</div>'
        )

    return f'<section class="comic-page {bg_class}">\n{"".join(layers)}\n{"".join(balloon_layers)}\n{chrome_html}\n{footer_html}\n</section>'


SVG_DEFS = """
<svg width="0" height="0" style="position:absolute;">
  <defs>
    <filter id="inkDropShadow" x="-10%" y="-10%" width="125%" height="125%">
      <feDropShadow dx="1.6" dy="2.0" stdDeviation="0.4" flood-color="#050609" flood-opacity="0.70"/>
    </filter>
  </defs>
</svg>
"""


def build_html_doc(storyboard: dict, lang: str, style_key: str, panels_dir: Path, embed_b64: bool) -> str:
    pages_html = "\n".join(
        render_page_html(p, lang, style_key, panels_dir, embed_b64)
        for p in storyboard["pages"]
    )
    title = html.escape(storyboard.get(f"title_{lang}", "The Netrunner's Creed"))
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8" />
<title>{title}</title>
<style>
{full_css(style_key)}
</style>
</head>
<body>
{SVG_DEFS}
{pages_html}
</body>
</html>
"""


def find_browser() -> str | None:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return str(p)
    return None


def export_pages_png(
    storyboard: dict, lang: str, style_key: str, panels_dir: Path, out_dir: Path, prefix: str = "page"
) -> list[Path]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    html_text = build_html_doc(storyboard, lang, style_key, panels_dir, embed_b64=False)
    tmp_html = out_dir / f"_render_{prefix}_{lang}_{style_key}.html"
    tmp_html.write_text(html_text, encoding="utf-8")

    exe = find_browser()
    png_paths: list[Path] = []
    with sync_playwright() as p:
        launch_kw = {"headless": True}
        if exe:
            launch_kw["executable_path"] = exe
        browser = p.chromium.launch(**launch_kw)
        context = browser.new_context(viewport={"width": PAGE_W_PX, "height": PAGE_H_PX}, device_scale_factor=2)
        page = context.new_page()
        page.goto(tmp_html.resolve().as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        loc = page.locator(".comic-page")
        for i in range(loc.count()):
            p_id = storyboard["pages"][i]["id"]
            out_png = out_dir / f"{prefix}{i+1:02d}_{style_key}_{lang}_{p_id}.png"
            loc.nth(i).screenshot(path=str(out_png), type="png")
            png_paths.append(out_png)
        browser.close()
    tmp_html.unlink(missing_ok=True)
    return png_paths


def build_qa_sheets(page_pngs: list[Path], out_dir: Path, lang: str, per_sheet: int = 10, cols: int = 5) -> None:
    thumb_w, thumb_h = 360, 540
    pad, hdr = 12, 24
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    total_pages = len(page_pngs)
    total_sheets = math.ceil(total_pages / per_sheet)
    for s_idx in range(total_sheets):
        start_i = s_idx * per_sheet
        chunk = page_pngs[start_i : start_i + per_sheet]
        end_p = start_i + len(chunk)
        rows = math.ceil(len(chunk) / cols)
        sw = pad + cols * (thumb_w + pad)
        sh = pad + rows * (thumb_h + hdr + pad)
        canvas = Image.new("RGB", (sw, sh), (18, 20, 26))
        draw = ImageDraw.Draw(canvas)
        for i, png in enumerate(chunk):
            r, c = divmod(i, cols)
            x = pad + c * (thumb_w + pad)
            y = pad + r * (thumb_h + hdr + pad)
            with Image.open(png) as im:
                thumb = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
                canvas.paste(thumb, (x, y + hdr))
            draw.rectangle([x, y, x + thumb_w, y + hdr], fill=(32, 36, 48))
            draw.text((x + 6, y + 4), png.stem, fill=(252, 238, 10), font=font)
        qa_path = out_dir / f"qa_{lang}_p{start_i + 1:02d}_{end_p:02d}.jpg"
        canvas.save(qa_path, quality=88)
        print(f"[qa:{lang}] wrote {qa_path.name}")


def compile_language(storyboard: dict, lang: str, style_key: str, panels_dir: Path, out_dir: Path, prefix: str) -> None:
    import fitz
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    pages_dir = out_dir / f"pages_{lang}"
    pages_dir.mkdir(parents=True, exist_ok=True)
    pages = storyboard["pages"]

    exe = find_browser()
    css = full_css(style_key)
    pdf_path = out_dir / f"{prefix}_{lang.upper()}.pdf"
    cbz_path = out_dir / f"{prefix}_{lang.upper()}.cbz"

    all_sections = [render_page_html(p, lang, style_key, panels_dir, embed_b64=False) for p in pages]
    html_full = (
        f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'>"
        f"<style>{css}</style></head><body>{SVG_DEFS}{''.join(all_sections)}</body></html>"
    )
    (out_dir / f"{prefix}_{lang.upper()}.html").write_text(html_full, encoding="utf-8")

    merged = fitz.open()
    page_pngs: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as pw:
            launch_kw = {"headless": True}
            if exe:
                launch_kw["executable_path"] = exe
            browser = pw.chromium.launch(**launch_kw)
            context = browser.new_context(viewport={"width": PAGE_W_PX, "height": PAGE_H_PX}, device_scale_factor=2.0)
            tab = context.new_page()
            for idx, page_obj in enumerate(pages, start=1):
                sec_html = render_page_html(page_obj, lang, style_key, panels_dir, embed_b64=True)
                doc_html = (
                    f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'>"
                    f"<style>{css}</style></head><body>{SVG_DEFS}{sec_html}</body></html>"
                )
                tab.set_content(doc_html, wait_until="load")
                tab.evaluate("document.fonts.ready")
                png_out = pages_dir / f"{lang}_p{idx:02d}_{page_obj['id']}.png"
                tab.screenshot(path=str(png_out), type="png")
                page_pngs.append(png_out)

                single_pdf = tmp_dir / f"p{idx:02d}.pdf"
                tab.pdf(
                    path=str(single_pdf),
                    width=f"{PAGE_W_PX}px",
                    height=f"{PAGE_H_PX}px",
                    margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                    print_background=True,
                )
                with fitz.open(single_pdf) as spdf:
                    merged.insert_pdf(spdf)
            browser.close()

    merged.save(str(pdf_path), deflate=True, garbage=3)
    merged.close()

    with zipfile.ZipFile(cbz_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for png in page_pngs:
            zf.write(png, arcname=png.name)

    build_qa_sheets(page_pngs, out_dir, lang)
    mb = pdf_path.stat().st_size / (1024 * 1024)
    print(f"[compile:{lang}] PDF={pdf_path.name} ({mb:.1f} MB), CBZ={cbz_path.name}, pages={len(page_pngs)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", type=Path, required=True)
    ap.add_argument("--style", choices=["A", "B", "C"], default="B")
    ap.add_argument("--langs", nargs="+", choices=["es", "en"], default=["es", "en"])
    ap.add_argument("--panels-dir", type=Path, default=COMIC_DIR / "panels")
    ap.add_argument("--out-dir", type=Path, default=COMIC_DIR / "output")
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    storyboard = json.loads(args.storyboard.read_text(encoding="utf-8"))
    errors = validate_storyboard(storyboard)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        sys.exit(2)
    if args.check_only:
        print("[check-only] Storyboard validation PASSED.")
        return

    prefixes = {"es": "S_A_N_T_A_v2077_Comic_Completo", "en": "S_A_N_T_A_v2077_Full_Comic"}
    for lang in args.langs:
        compile_language(storyboard, lang, args.style, args.panels_dir, args.out_dir, prefixes[lang])


if __name__ == "__main__":
    main()
