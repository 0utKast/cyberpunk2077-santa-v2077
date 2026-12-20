# -*- coding: utf-8 -*-
"""
Genera y masteriza 4 villancicos instrumentales cyberpunk originales mediante
ElevenLabs Music API (POST /v1/music) para «S.A.N.T.A. v2.077» (SantaV2077).

Cumplimiento obligatorio:
  - ELEVENLABS_API_KEY cargada exclusivamente vía cp2077_config.load_env_var().
  - No toca ni modifica la voz PVC protegida de Jesús Conde (Ktc4t7ceezAxKSLnym7E).
  - Salida estéreo 44.1 kHz Ogg Vorbis (-19 LUFS, fade-in 1.2 s / fade-out 1.8 s).
  - Actualiza audio_durations.json sin sobrescribir las voces existentes.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "scripts"))
import cp2077_config as cfg  # noqa: E402

PROTECTED_VOICE_IDS: set[str] = {"Ktc4t7ceezAxKSLnym7E"}

MUSIC_DIR = MOD_ROOT / "files" / "r6" / "audioware" / "SantaV2077" / "audio" / "music"
DURATIONS_JSON = MOD_ROOT / "tools" / "audio_durations.json"

MUSIC_API_URL = "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192"
DEFAULT_LENGTH_MS = 45000
MODEL_CANDIDATES: tuple[str, ...] = ("music_v1", "music_v2_5")

CAROL_SPECS: list[dict[str, str]] = [
    {
        "id": "santa_carol_01",
        "title": "Kringle Mall Synth-Pop",
        "prompt": (
            "Upbeat retro-futuristic 1980s cyberpunk shopping-mall synth-pop Christmas carol, "
            "cheerful sleigh bells, bright glockenspiel and celesta holiday melody, cheesy FM electric "
            "piano festive chords, bouncy synth bassline, looping corporate holiday jingle vibe, "
            "instrumental only, no vocals"
        ),
    },
    {
        "id": "santa_carol_02",
        "title": "Hacked Vending Arcade Carol",
        "prompt": (
            "Playful cyberpunk arcade holiday carol, sparkling music-box chimes, crisp sleigh-bell "
            "rhythm, jolly bouncing retro synth arpeggios, warm nostalgic festive brass synth pads, "
            "sounds like a hacked Night City vending machine playing Christmas tunes, "
            "instrumental only, no vocals"
        ),
    },
    {
        "id": "santa_carol_03",
        "title": "Corporate Holiday Muzak",
        "prompt": (
            "Comically cheerful corporate elevator lounge Christmas carol Muzak, warm vibraphone and "
            "celesta festive melody, gentle rhythmic sleigh bells, smooth retro bossa-nova synth chords, "
            "relentlessly happy holiday background music, instrumental only, no vocals"
        ),
    },
    {
        "id": "santa_carol_04",
        "title": "Neon Winter Promo Anthem",
        "prompt": (
            "Energetic cheeky festive synthwave Christmas carol anthem, bright tubular bells, crisp "
            "jingle-bell percussion, uplifting retro holiday lead synth melody, joyful corporate winter "
            "promo broadcast music, instrumental only, no vocals"
        ),
    },
]


def _find_bin(name: str) -> str:
    hit = shutil.which(name)
    if hit:
        return hit
    raise RuntimeError(f"No se encontró el binario '{name}' en PATH.")


def _measure_duration(ffprobe_bin: str, path: Path) -> dict[str, Any]:
    out = subprocess.check_output(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_name,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    info = json.loads(out)
    dur = float(info["format"]["duration"])
    st = info["streams"][0]
    return {
        "duration": dur,
        "codec_name": st.get("codec_name"),
        "sample_rate": int(st.get("sample_rate", 0)),
        "channels": int(st.get("channels", 0)),
    }


def _call_elevenlabs_music(api_key: str, prompt: str, model_id: str) -> bytes:
    payload = {
        "prompt": prompt,
        "music_length_ms": DEFAULT_LENGTH_MS,
        "model_id": model_id,
        "force_instrumental": True,
    }
    req = urllib.request.Request(
        MUSIC_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        return resp.read()


def _generate_mp3(api_key: str, prompt: str, preferred_model: str) -> tuple[bytes, str]:
    models_to_try = [preferred_model] + [m for m in MODEL_CANDIDATES if m != preferred_model]
    last_err: Exception | None = None
    for mid in models_to_try:
        try:
            data = _call_elevenlabs_music(api_key, prompt, mid)
            if len(data) < 16384:
                raise RuntimeError(f"Respuesta MP3 demasiado pequeña ({len(data)} B) para {mid}")
            return data, mid
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"[HTTP {e.code}] model_id={mid}: {body[:400]}")
            last_err = RuntimeError(f"HTTP {e.code} ({mid}): {body[:400]}")
            if e.code in (400, 422):
                # Reintentar con el siguiente candidato de model_id
                continue
            raise last_err
    raise last_err or RuntimeError("Fallo desconocido llamando a ElevenLabs Music API.")


def _master_to_ogg(ffmpeg_bin: str, ffprobe_bin: str, src_mp3: Path, dst_ogg: Path) -> dict[str, Any]:
    raw_info = _measure_duration(ffprobe_bin, src_mp3)
    raw_dur = float(raw_info["duration"])
    fade_out_start = max(1.0, raw_dur - 1.8)
    af = (
        f"highpass=f=80,lowpass=f=12500,"
        f"loudnorm=I=-19:TP=-2:LRA=8,"
        f"afade=t=in:st=0:d=1.2,"
        f"afade=t=out:st={fade_out_start:.3f}:d=1.8"
    )
    dst_ogg.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(src_mp3),
        "-af",
        af,
        "-ar",
        "44100",
        "-ac",
        "2",
        "-c:a",
        "libvorbis",
        "-q:a",
        "5",
        str(dst_ogg),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return _measure_duration(ffprobe_bin, dst_ogg)


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera 4 villancicos instrumentales en ElevenLabs para SantaV2077")
    parser.add_argument("--force", action="store_true", help="Regenera incluso si el .ogg ya existe (> 50 KB)")
    args = parser.parse_args()

    api_key = cfg.load_env_var("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("No se encontró ELEVENLABS_API_KEY vía cp2077_config.load_env_var.")
    ffmpeg_bin = _find_bin("ffmpeg")
    ffprobe_bin = _find_bin("ffprobe")

    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    durations: dict[str, float] = {}
    if DURATIONS_JSON.exists():
        durations = json.loads(DURATIONS_JSON.read_text(encoding="utf-8"))

    active_model = MODEL_CANDIDATES[0]
    results: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="santa_carols_") as tmp_dir:
        tmp_root = Path(tmp_dir)
        for spec in CAROL_SPECS:
            cid = spec["id"]
            dst_ogg = MUSIC_DIR / f"{cid}.ogg"
            if not args.force and dst_ogg.exists() and dst_ogg.stat().st_size > 50 * 1024:
                info = _measure_duration(ffprobe_bin, dst_ogg)
                print(f"[SKIP] {cid}.ogg ya existe ({info['duration']:.2f}s, {dst_ogg.stat().st_size} B)")
            else:
                print(f"[GEN] {cid} — {spec['title']} (model={active_model}, {DEFAULT_LENGTH_MS} ms)...")
                mp3_bytes, used_model = _generate_mp3(api_key, spec["prompt"], active_model)
                active_model = used_model
                tmp_mp3 = tmp_root / f"{cid}.mp3"
                tmp_mp3.write_bytes(mp3_bytes)
                info = _master_to_ogg(ffmpeg_bin, ffprobe_bin, tmp_mp3, dst_ogg)
                print(
                    f"[OK] {cid}.ogg ({used_model}) | {info['duration']:.2f}s | "
                    f"{info['codec_name']} {info['sample_rate']}Hz {info['channels']}ch | "
                    f"{dst_ogg.stat().st_size} B"
                )

            if info["codec_name"] != "vorbis" or info["duration"] <= 20.0 or dst_ogg.stat().st_size <= 100 * 1024:
                raise RuntimeError(f"Verificación fallida en {dst_ogg}: {info} size={dst_ogg.stat().st_size}")

            durations[f"music/{cid}.ogg"] = round(float(info["duration"]), 3)
            results.append({"id": cid, "title": spec["title"], "size": dst_ogg.stat().st_size, **info})

    DURATIONS_JSON.write_text(json.dumps(dict(sorted(durations.items())), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DURATIONS UPDATED] {DURATIONS_JSON} (total entries={len(durations)})")
    print("\nRESUMEN:")
    for r in results:
        print(f"  {r['id']}.ogg ({r['title']}): {r['duration']:.3f}s | {r['size']} B")


if __name__ == "__main__":
    main()
