# -*- coding: utf-8 -*-
"""
render_santa_master_and_docs.py
===============================
1. Composites Tracks 1 (16 muted 4K clips) + 2 (130.00 s 48 kHz master audio) +
   3 (9 4K RGBA .mov overlays) via FFmpeg + RTX h264_nvenc into:
   KIT_CAMTASIA_TRAILER_SANTA_V2077_EN/Santa_v2077_Trailer_EN_4K_Master.mp4
2. Verifies native 4K UHD (3840x2160 @ 30 fps CFR, 130.0 s, 48 kHz stereo) via ffprobe.
3. Generates 16-frame 4x4 QA sheet: trailer_santa_v2077/verify_santa_master_16frames.jpg
4. Writes Camtasia assembly guide & YouTube Studio EN/ES metadata verified free of '<' and '>'
   and including mandatory plain-text https://videotutoriales.com/.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import time

from PIL import Image, ImageDraw

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_SANTA_V2077_EN"
AUDIO_DIR = KIT_DIR / "01_AUDIO"

CLIPS_MANIFEST = WORK_DIR / "clips_manifest.json"
OVERLAYS_MANIFEST = WORK_DIR / "overlays_manifest.json"
CONCAT_TXT = WORK_DIR / "concat_16_clips_4k.txt"
FILTER_SCRIPT = WORK_DIR / "master_santa_filtergraph.txt"
OUT_MASTER_MP4 = KIT_DIR / "Santa_v2077_Trailer_EN_4K_Master.mp4"
MASTER_AUDIO_WAV = AUDIO_DIR / "00_MASTER_AUDIO_130S_SANTA_V2077_EN.wav"
QA_GRID_JPG = WORK_DIR / "verify_santa_master_16frames.jpg"
DOCS_MD = KIT_DIR / "LEEME_MONTAJE_CAMTASIA_SEGUNDO_A_SEGUNDO.md"
YOUTUBE_TXT = KIT_DIR / "YOUTUBE_METADATA_EN_ES.txt"

FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"
FFPROBE_BIN = shutil.which("ffprobe") or r"C:\ProgramData\chocolatey\bin\ffprobe.EXE"

TOTAL_SEC = 130.0
QA_TIMESTAMPS = [
    5.0,  15.5,  23.5,  31.5,
    37.5, 44.5,  54.0,  63.5,
    71.5, 78.0,  83.0,  90.0,
    100.0, 110.0, 117.5, 125.0,
]

OVERLAY_NOTES = {
    0: "Hero Title 4K (S.A.N.T.A. v2.077 — Holiday Dark Comedy Mod)",
    1: "Top-Left Character Tag (Ricky 'Bargains' Goya — LIVE, clears subtitles)",
    2: "Lower Third (KringleOS Trail — Vending Machines & Naughty List)",
    3: "Character Slate (Nicholas Noel / S.A.N.T.A. v2.077 — Custom 3D NPC)",
    4: "Lower Third (Act II-A — Philanthropist ATM & Scavs)",
    5: "Lower Third (Act II-B & II-C — Confession Kiosk & Carol Repeater)",
    6: "Lower Third (Act III — Ad Relay Courtyard & Barbara Cat)",
    7: "Lower Third (Act IV — 3 Endings, Tactical Coal & HUD Reward Card)",
    8: "Grand Finale Endcard 4K (Free on Nexus Mods & GitHub + videotutoriales.com)",
}


def detect_nvenc() -> bool:
    try:
        out = subprocess.check_output([FFMPEG_BIN, "-v", "error", "-hide_banner", "-encoders"], text=True)
        return "h264_nvenc" in out
    except Exception:
        return False


def build_concat_and_filtergraph(clips: list[dict], overlays: list[dict]) -> None:
    concat_lines = []
    for c in clips:
        p = pathlib.Path(c["muted_path"])
        assert p.is_file(), f"Missing 4K clip: {p}"
        fwd = p.as_posix().replace("'", "'\\''")
        concat_lines.append(f"file '{fwd}'")
    CONCAT_TXT.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    fg_parts = ["[0:v]fps=30,scale=3840:2160,setpts=PTS-STARTPTS,format=rgba[v0];"]
    n_ov = len(overlays)
    for i, ov in enumerate(overlays, start=1):
        mov_p = pathlib.Path(ov["mov_path"])
        assert mov_p.is_file() and mov_p.stat().st_size > 10000, f"Missing/empty overlay: {mov_p}"
        st = float(ov["start_sec"])
        en = float(ov["end_sec"])
        fg_parts.append(f"[{i}:v]setpts=PTS-STARTPTS+{st:.3f}/TB[ov{i}];")
        fg_parts.append(
            f"[v{i-1}][ov{i}]overlay=0:0:format=rgb:eof_action=pass:enable='between(t,{st:.3f},{en:.3f})'[v{i}];"
        )
    fg_parts.append(f"[v{n_ov}]format=yuv420p[vout]")
    FILTER_SCRIPT.write_text("\n".join(fg_parts), encoding="utf-8")


def render_4k_master(overlays: list[dict]) -> None:
    assert MASTER_AUDIO_WAV.is_file(), f"Missing master audio WAV: {MASTER_AUDIO_WAV}"
    t0 = time.time()
    use_nvenc = detect_nvenc()
    v_enc = (
        ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-maxrate", "65M", "-bufsize", "130M"]
        if use_nvenc
        else ["-c:v", "libx264", "-preset", "medium", "-crf", "16"]
    )
    cmd = [
        FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "warning", "-stats",
        "-f", "concat", "-safe", "0", "-i", str(CONCAT_TXT),
    ]
    for ov in overlays:
        cmd.extend(["-i", str(ov["mov_path"])])
    audio_idx = len(overlays) + 1
    cmd.extend(["-i", str(MASTER_AUDIO_WAV)])
    fg_text = FILTER_SCRIPT.read_text(encoding="utf-8")
    cmd.extend([
        "-filter_complex", fg_text,
        "-map", "[vout]",
        "-map", f"{audio_idx}:a",
        *v_enc,
        "-r", "30",
        "-fps_mode", "cfr",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "320k",
        "-ar", "48000",
        "-ac", "2",
        "-movflags", "+faststart",
        "-t", f"{TOTAL_SEC:.1f}",
        str(OUT_MASTER_MP4),
    ])
    print(f"=== Rendering Native 4K UHD (3840x2160 @ 30fps CFR) Master -> {OUT_MASTER_MP4.name} ===")
    subprocess.run(cmd, check=True)
    mb = OUT_MASTER_MP4.stat().st_size / (1024 * 1024)
    print(f"  [OK] Master MP4 encoded ({mb:.1f} MB in {time.time() - t0:.1f}s)")


def verify_master_ffprobe() -> dict:
    res = subprocess.run([
        FFPROBE_BIN, "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-show_entries", "format=duration,bit_rate,size",
        "-of", "json",
        str(OUT_MASTER_MP4),
    ], check=True, capture_output=True, text=True)
    info = json.loads(res.stdout)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dur = float(info["format"]["duration"])
    w, h = int(vs["width"]), int(vs["height"])
    num, den = vs["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    sr, ch = int(aus["sample_rate"]), int(aus["channels"])
    mbps = float(info["format"].get("bit_rate", 0)) / 1_000_000.0
    assert w == 3840 and h == 2160, f"Bad resolution: {w}x{h}"
    assert 29.9 <= fps <= 30.1, f"Bad FPS: {fps:.3f}"
    assert 129.5 <= dur <= 130.5, f"Bad duration: {dur:.3f}s"
    assert sr == 48000 and ch == 2, f"Bad audio: {sr} Hz {ch}ch"
    print(f"  [FFPROBE OK] {w}x{h} @ {fps:.2f} fps | {dur:.2f}s | {mbps:.1f} Mbps | {aus['codec_name']} {sr} Hz {ch}ch")
    return {"width": w, "height": h, "fps": fps, "duration": dur, "sample_rate": sr, "channels": ch, "bitrate_mbps": mbps}


def extract_16frame_qa_grid() -> None:
    tmp_dir = WORK_DIR / "_tmp_qa_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tw, th = 960, 540
    cols, rows = 4, 4
    grid = Image.new("RGB", (cols * tw, rows * th), (7, 12, 18))
    draw = ImageDraw.Draw(grid)
    for i, ts in enumerate(QA_TIMESTAMPS):
        fpng = tmp_dir / f"f_{i:02d}.png"
        subprocess.run([
            FFMPEG_BIN, "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(OUT_MASTER_MP4),
            "-frames:v", "1", str(fpng),
        ], check=True)
        im = Image.open(fpng).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x, y = c * tw, r * th
        grid.paste(im, (x, y))
        draw.rectangle([x + 8, y + 8, x + 235, y + 36], fill=(7, 12, 18))
        draw.text((x + 16, y + 14), f"F{i + 1:02d}  t = {ts:6.1f}s", fill=(245, 184, 65))
        fpng.unlink(missing_ok=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    grid.save(QA_GRID_JPG, quality=90)
    print(f"  [OK] QA Sheet -> {QA_GRID_JPG}")


def generate_camtasia_guide_md(clips: list[dict], overlays: list[dict], probe: dict) -> None:
    def fmt_mmss(sec: float) -> str:
        m = int(sec // 60)
        s = sec - m * 60
        return f"{m}:{s:05.2f}"

    lines = [
        "# Guía de Montaje Camtasia Segundo a Segundo — S.A.N.T.A. v2.077 (English Trailer Kit 4K)",
        "",
        "## 1. Ajustes de Proyecto Camtasia (4K UHD Nativo)",
        "- **Resolución:** `3840 × 2160` (4K UHD nativo).",
        "- **Fotogramas por segundo:** `30 fps` CFR.",
        "- **Duración exacta:** `2:10.00` (`130.00 s`).",
        "- **Audio:** `48 000 Hz`, estéreo.",
        f"- **Máster listo para YouTube:** `Santa_v2077_Trailer_EN_4K_Master.mp4` (`{probe['width']}×{probe['height']}`, `{probe['fps']:.2f} fps`, `{probe['duration']:.2f} s`, `{probe['bitrate_mbps']:.1f} Mbps`).",
        "",
        "## 2. Pista 1 (Audio Maestro): `01_AUDIO/` desde `0:00.00`",
        "- **Principal (John Doe Deep):** `01_AUDIO/00_MASTER_AUDIO_130S_SANTA_V2077_EN.wav`",
        "- **Alternativa (Daniel Broadcaster):** `01_AUDIO/02_MASTER_ALT_130S_SANTA_V2077_EN.wav`",
        "- **Solo voces:** `01_AUDIO/01_VOICES_ONLY_130S_SANTA_V2077_EN.wav`",
        "- **Solo banda sonora (4 villancicos cyberpunk):** `01_AUDIO/03_MUSIC_ONLY_130S_CYBERPUNK_CAROLS.wav`",
        "",
        "## 3. Pista 2 (Vídeo 4K sin audio): `02_CLIPS_VIDEO/`",
        "| # | Archivo `.mp4` (4K @ 30 fps) | Inicio | Fin | Duración | Escena |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ]
    for c in clips:
        t0, t1, dur = float(c["t0"]), float(c["t1"]), float(c["dur"])
        live_info = f" *(Live: {c['sp_start']:.2f}s–{c['sp_end']:.2f}s)*" if c.get("is_live") and c.get("sp_start") is not None else ""
        lines.append(f"| {c['idx']:02d} | `{c['file_name']}` | `{fmt_mmss(t0)}` | `{fmt_mmss(t1)}` | `{dur:.2f}s` | {c['desc']}{live_info} |")

    lines.extend([
        "",
        "## 4. Pista 3 (Gráficos 4K Transparentes RGBA): `03_ANIMACIONES_MOV/`",
        "| # | Archivo `.mov` (PNG RGBA) | Entrada | Salida | Duración | Elemento |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ])
    for i, ov in enumerate(overlays):
        st, dur = float(ov["start_sec"]), float(ov["duration"])
        lines.append(f"| {i+1:02d} | `{ov['mov_name']}` | `{fmt_mmss(st)}` | `{fmt_mmss(st+dur)}` | `{dur:.2f}s` | {OVERLAY_NOTES.get(i, ov['mov_name'])} |")

    DOCS_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  [OK] Camtasia guide -> {DOCS_MD}")


def generate_youtube_metadata() -> None:
    title_en = "S.A.N.T.A. v2.077 — Official 4K Trailer | Cyberpunk 2077 Holiday Dark Comedy Quest Mod"
    desc_en = """S.A.N.T.A. v2.077 — A complete bilingual (English & Spanish) Cyberpunk 2077 Base Game (2.x) dark-comedy quest mod featuring a custom 3D Santa NPC, dual-layer holocall, 96 voiced lines, 4 original cyberpunk Christmas carols, and 3 distinct endings.

All mods, trailers, comics, and updates:
https://videotutoriales.com/

When a street actor named Nicholas Noel gets stuck with a busted 2055 holiday promo chip (KringleOS) in his skull, desperate ad agent Ricky "Bargains" Goya hires V to unplug him before Kiroshi and Militech sue everyone into oblivion. The catch? The AI is giving things away for free—and Night City hates charity.

WHAT THIS MOD INCLUDES (100% Base Game 2.x · Zero Phantom Liberty dependencies · Open Permissions):
• Custom 3D NPC: Nicholas Noel / S.A.N.T.A. v2.077 with a Kiroshi monocle and glowing KringleOS temple LED.
• Full Bilingual Voice Acting (English & Spanish) with JALI 30 FPS lip-sync and expressive multi-beat body gestures (switches automatically with game language).
• Dual-layer opening holocall with Ricky "Bargains" Goya and corporate standoff with Barbara Cat.
• Multi-act Heywood (The Glen) storyline: Possessed Burrito Machine, Naughty List terminal, Philanthropist ATM combat, Confession Kiosk & Carol Repeater non-combat comedy missions, Brand Repo encounter, and Ad Relay Courtyard finale.
• Original Cyberpunk Christmas Carol Soundtrack: 4 custom instrumental tracks that play automatically from the Burrito Machine until V silences the Carol Repeater.
• 3 Distinct Endings + Iconic Loot: Unlock the upgraded "Tactical Coal" thermal pistol (+28 Thermal Damage, +18% Crit Chance, -15% Reload Time), 6 custom lore shards, and a live HUD Reward Summary Card.

CHAPTERS:
0:00 — Opening Holocall: Ricky "Bargains" Goya
0:12 — S.A.N.T.A. v2.077 Title Reveal
0:19 — Act I: Ricky in The Glen Plaza & Possessed Burrito Machine
0:35 — KringleOS Trail & Night City Naughty List 2077
0:40 — Meeting Nicholas Noel / S.A.N.T.A. v2.077
1:07 — Act II-A: Philanthropist ATM Scav Raid
1:16 — Act II-B & II-C: Confession Kiosk & Carol Repeater
1:26 — Act III: Ad Relay Courtyard & Barbara Cat
1:46 — Act IV: 3 Endings, HUD Reward Card & Tactical Coal
2:00 — Free on Nexus Mods & GitHub (100% Open Permissions)

Portal & full release hub:
https://videotutoriales.com/
"""
    title_es = "S.A.N.T.A. v2.077 — Tráiler Oficial 4K | Mod de Comedia Negra Navideña para Cyberpunk 2077"
    desc_es = """S.A.N.T.A. v2.077 — Mod de misión completo y bilingüe (español e inglés) para Cyberpunk 2077 (juego base 2.x) con NPC 3D propio de Santa, videollamada de doble capa, 96 líneas dobladas, 4 villancicos cyberpunk originales y 3 finales distintos.

Portal central con todos los mods, cómics, vídeos y lanzamientos:
https://videotutoriales.com/

Un actor callejero llamado Nicolás Noel se queda atrapado con un implante publicitario barato de 2055 (KringleOS) en el cráneo y empieza a regalar burritos, cafés y facturas médicas borradas por todo The Glen. Ricky "Chollos" Goya contrata a V para desenchufarlo antes de que Kiroshi y Militech los demanden hasta el olvido.

QUÉ INCLUYE EL MOD (100% Juego Base 2.x · Sin Phantom Liberty · Permisos Abiertos):
• NPC 3D propio de Nicolás Noel / S.A.N.T.A. v2.077 con monóculo Kiroshi y LED luminoso KringleOS en la sien.
• Doblaje completo en español e inglés con sincronización labial JALI a 30 FPS y gestos corporales expresivos.
• Videollamada de apertura de doble capa con Ricky "Chollos" Goya y enfrentamiento cara a cara con Bárbara Cat.
• Misiones variadas en The Glen: Máquina de Burritos poseída, Lista de Niños Malos, Cajero Filántropo, Quiosco de Confesiones, Repetidor de Villancicos, paquete embargado y Patio del Relé Publicitario.
• Banda sonora original de 4 villancicos instrumentales cyberpunk que suenan desde la máquina de burritos hasta silenciar el repetidor.
• 3 finales distintos + pistola icónica "El Carbón Táctico" (+28 Daño Térmico, +18% Crítico, -15% Recarga), 6 fragmentos (shards) y ficha visual de recompensas en el HUD.

CAPÍTULOS:
0:00 — Videollamada de apertura: Ricky "Chollos" Goya
0:12 — Presentación de S.A.N.T.A. v2.077
0:19 — Acto I: Ricky en The Glen y Máquina de Burritos poseída
0:35 — Rastro de KringleOS y Lista de Niños Malos 2077
0:40 — Encuentro con Nicolás Noel / S.A.N.T.A. v2.077
1:07 — Acto II-A: Asalto al Cajero Filántropo
1:16 — Actos II-B y II-C: Quiosco de Confesiones y Repetidor de Villancicos
1:26 — Acto III: Patio del Relé y Bárbara Cat
1:46 — Acto IV: 3 finales, ficha de recompensas y El Carbón Táctico
2:00 — Gratis en Nexus Mods y GitHub (Permisos Abiertos)

Portal central:
https://videotutoriales.com/
"""
    tags = (
        "Cyberpunk 2077, Cyberpunk 2077 Mod, S.A.N.T.A. v2.077, Cyberpunk Holiday Mod, "
        "Cyberpunk Quest Mod, Tactical Coal, Night City, The Glen, Custom 3D NPC, 4K Trailer"
    )
    full_txt = (
        f"=== ENGLISH ===\nTITLE:\n{title_en}\n\nDESCRIPTION:\n{desc_en}\n"
        f"=== SPANISH ===\nTITLE:\n{title_es}\n\nDESCRIPTION:\n{desc_es}\n"
        f"=== TAGS ===\n{tags}\n"
    )
    assert "<" not in full_txt and ">" not in full_txt, "YouTube metadata must contain ZERO '<' or '>'!"
    assert "https://videotutoriales.com/" in desc_en and "https://videotutoriales.com/" in desc_es
    YOUTUBE_TXT.write_text(full_txt, encoding="utf-8")
    print(f"  [OK] YouTube metadata verified (0 '<' or '>', portal link included) -> {YOUTUBE_TXT}")


def main() -> None:
    clips = json.loads(CLIPS_MANIFEST.read_text(encoding="utf-8"))
    overlays = json.loads(OVERLAYS_MANIFEST.read_text(encoding="utf-8"))
    build_concat_and_filtergraph(clips, overlays)
    render_4k_master(overlays)
    probe = verify_master_ffprobe()
    extract_16frame_qa_grid()
    generate_camtasia_guide_md(clips, overlays, probe)
    generate_youtube_metadata()


if __name__ == "__main__":
    main()
