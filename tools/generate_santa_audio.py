# -*- coding: utf-8 -*-
"""
Motor completo de diseño vocal preciso, selección acústica autónoma (F0 mediano),
SFX de cascabel censor y síntesis ES/EN para «S.A.N.T.A. v2.077» (SantaV2077).

Cumplimiento obligatorio:
  - ELEVENLABS_API_KEY cargada exclusivamente vía cp2077_config.load_env_var().
  - Protección inviolable de la voz PVC personal de Jesús Conde (Ktc4t7ceezAxKSLnym7E).
  - Alerta automática si quedan < 10 slots libres en ElevenLabs.
  - Diseño vocal 100 % original con prompt preciso según edad/complexión del NPC (eleven_ttv_v3).
  - Selección autónoma del agente basada en F0 y carácter (sin pasar múltiples muestras).
  - Síntesis con eleven_v4 + etiquetas expresivas y validador fonético previo (ES/EN).
  - Masterizado limpio (highpass=f=65,alimiter=limit=0.88) o altavoz diegético (PA_SPEAKER_FILTER).
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np
import yaml

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "scripts"))
sys.path.insert(0, str(MOD_ROOT / "tools"))
import cp2077_config as cfg  # noqa: E402
from santa_lines_data import SANTA_LINES  # noqa: E402

PROTECTED_VOICE_IDS: set[str] = {"Ktc4t7ceezAxKSLnym7E"}

AUDIO_ROOT = MOD_ROOT / "files" / "r6" / "audioware" / "SantaV2077"
AUDIO_ES_DIR = AUDIO_ROOT / "audio" / "es"
AUDIO_EN_DIR = AUDIO_ROOT / "audio" / "en"
AUDIO_SFX_DIR = AUDIO_ROOT / "audio" / "sfx"
MANIFEST_YAML = AUDIO_ROOT / "SantaV2077.yaml"
CANDIDATES_JSON = MOD_ROOT / "tools" / "voice_audition_candidates.json"
CUSTOM_VOICES_JSON = MOD_ROOT / "tools" / "custom_voices.json"
DURATIONS_JSON = MOD_ROOT / "tools" / "audio_durations.json"
AUDITION_DIR = Path.home() / "Desktop" / "Audicion_Voces_SANTA_v2077"

VOICE_DESIGN_MODEL_ID = "eleven_ttv_v3"
DEFAULT_TTS_MODEL_ID = "eleven_v4"
CLEAN_VOCAL_FILTER = "highpass=f=65,alimiter=limit=0.88"
PA_SPEAKER_FILTER = "highpass=f=240,lowpass=f=3800,acompressor=threshold=-14dB:ratio=3,alimiter=limit=0.88"

AUDIOWARE_ACTIVE_LOCALES: tuple[str, ...] = (
    "es-es", "es-mx", "en-us",
)

CANONICAL_V_ES_VOICES: dict[str, str] = {
    "v_fem": "yKSdWc9iLoqy8SKr3vVg",
    "v_male": "zIybPyqdVFC18UIjxJ7x",
}

V_EN_DESIGN_SPECS: list[dict[str, str]] = [
    {
        "role": "v_fem",
        "voice_name": "CP2077_V_Fem_EN",
        "voice_description": (
            "27-year-old female cyberpunk mercenary from Night City speaking crisp, natural American English. "
            "Slightly raspy, street-smart edge, dry sarcasm, confident and grounded delivery under pressure. "
            "No cartoonish tone, no overly polished commercial announcer sheen, no high-pitched youthful voice."
        ),
        "sample_text": (
            "A Santa handing out free burritos in The Glen? Sounds like a quiet Tuesday in Night City. "
            "Send me the coords, Ricky, I'll take a look before Kiroshi sends a lawyer with a rifle."
        ),
    },
    {
        "role": "v_male",
        "voice_name": "CP2077_V_Male_EN",
        "voice_description": (
            "28-year-old male cyberpunk mercenary from Night City speaking natural gritty American English. "
            "Warm-low baritone-tenor with slight streetwise rasp, dry humor, calm and pragmatic under pressure. "
            "No radio-announcer boom, no exaggerated trailer voice, no nasal teenager tone."
        ),
        "sample_text": (
            "A Santa handing out free burritos in The Glen? Sounds like a quiet Tuesday in Night City. "
            "Send me the coords, Ricky, I'll take a look before Kiroshi sends a lawyer with a rifle."
        ),
    },
]

NICOLAS_ES_DEEP_SPEC: dict[str, str] = {
    "role": "nicolas",
    "lang": "es",
    "voice_name": "CP2077_SantaV2077_NicolasNoel_ES",
    "voice_description": (
        "Hombre mayor corpulento de unos sesenta y cinco años en español neutro peninsular (Castilla), "
        "de barba blanca y pecho ancho; bajo-barítono muy grave, profundo, grueso y ligeramente rasgado "
        "por la edad y el cansancio, con resonancia pectoral pesada de hombre grande y maduro. "
        "Humor socarrón, ironía cansada y capacidad para fingir entusiasmo exagerado con voz rota de "
        "señor mayor. Cero voz juvenil, cero timbre agudo y cero tono de presentador joven."
    ),
    "sample_text": (
        "Ho, ho, hola, cliente potencial. Escaneo óptico terminado: historial de homicidios excesivo. "
        "Te corresponde carbón táctico de grado militar. Ay, Uve, por favor sácame este bicho de la cabeza... "
        "a mis años ya no estoy para andar repartiendo burritos gratis por Night City."
    ),
}

NICOLAS_ES_DEEPER_FALLBACK_SPEC: dict[str, str] = {
    **NICOLAS_ES_DEEP_SPEC,
    "voice_description": (
        "Anciano grande y robusto de sesenta y ocho años en español de España peninsular; voz de bajo "
        "profundo y cavernoso, sumamente grave, áspera, ronca y cansada de abuelo veterano que ha vivido "
        "demasiado. Habla pausado con peso grave en el pecho, sarcasmo seco y risa ronca de señor mayor. "
        "Absolutamente prohibida cualquier voz joven, ligera o aguda."
    ),
}


def _find_bin(name: str) -> str:
    hit = shutil.which(name)
    if hit:
        return hit
    fb = Path(r"C:\Users\educa\AppData\Local\Microsoft\WinGet\Links") / f"{name}.exe"
    if fb.is_file():
        return str(fb)
    raise RuntimeError(f"No se encontró {name} en PATH ni en WinGet Links.")


def _api_get_json(api_key: str, url: str, timeout: int = 30) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"xi-api-key": api_key, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _api_post_json(api_key: str, url: str, payload: dict[str, Any], accept: str = "application/json", timeout: int = 90) -> bytes:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": accept},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} en {url}: {body}") from exc


def _check_subscription_slots(api_key: str) -> None:
    sub = _api_get_json(api_key, "https://api.elevenlabs.io/v1/user/subscription")
    used = int(sub.get("voice_slots_used", 0))
    lim = int(sub.get("voice_limit", 0))
    free = lim - used
    chars_used = int(sub.get("character_count", 0))
    chars_lim = int(sub.get("character_limit", 0))
    print(f"[ElevenLabs] tier={sub.get('tier')} | chars={chars_used:,}/{chars_lim:,} | slots={used}/{lim} (LIBRES={free})")
    if free < 10:
        print(f"  [ALERTA] Quedan menos de 10 slots libres ({free}) — planificar limpieza de voces antiguas.")


def _check_phonetics(text: str, lang: str, label: str) -> None:
    """Validador fonético previo según elevenlabs-fonetica-es-en.md (ignora tokens [tag] y {{CASCABEL}})."""
    clean = re.sub(r"\{\{CASCABEL\}\}", " ", text)
    clean = re.sub(r"\[[a-z]+\]", " ", clean)
    if lang == "es":
        forbidden = [
            (r"\bC\+\+", "C++ literal (usa 'C plus plus')"),
            (r"\bRAII\b", "RAII sin deletrear (usa '\"erre a i i\",')"),
            (r"\bWebGPU\b", "WebGPU sin transcribir (usa 'Web Ge Pe U')"),
            (r"\bel famos[oa]\b|\bla famosa\b", "evitar 'el famoso/la famosa'"),
            (r"\bhache\b", "usar 'ache' sin h"),
            (r"\d+[.,]\d+", "decimal con dígito crudo (usa 'punto' en letras)"),
            (r"\b\d{2,}\b", "número crudo en ES TTS (escríbelo en letras)"),
            (r"\b[a-z]+_[a-z0-9_]+\b", "snake_case hablado prohibido"),
            (r"\b(?:fijaos|observad|ved|tenéis|venís|podéis|vuestr[oa]s?)\b", "usar singular 'tú'"),
        ]
        for pat, msg in forbidden:
            if re.search(pat, clean, flags=re.IGNORECASE):
                raise ValueError(f"[FONÉTICA ES] {label}: {msg} -> {text}")
    else:
        if re.search(r"\b[a-z]+_[a-z0-9_]+\b", clean):
            raise ValueError(f"[FONÉTICA EN] {label}: snake_case hablado prohibido -> {text}")


def _estimate_median_f0_hz(wav_path: Path, fmin: float = 65.0, fmax: float = 280.0) -> tuple[float, float]:
    """Estima (F0_mediano_Hz, F0_p25_Hz) vía autocorrelación rápida sobre ventanas sonoras."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    sig = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    frame_len = int(sr * 0.040)
    hop = int(sr * 0.015)
    min_lag = int(sr / fmax)
    max_lag = int(sr / fmin)
    rms_all = np.sqrt(np.mean(sig ** 2)) + 1e-9
    rms_thr = max(0.015, rms_all * 0.45)

    f0s = []
    win = np.hanning(frame_len)
    for start in range(0, len(sig) - frame_len, hop):
        seg = sig[start:start + frame_len]
        rms = float(np.sqrt(np.mean(seg ** 2)))
        if rms < rms_thr:
            continue
        seg = (seg - np.mean(seg)) * win
        # Autocorrelación por FFT
        nfft = 1 << (frame_len * 2 - 1).bit_length()
        spec = np.fft.rfft(seg, n=nfft)
        ac = np.fft.irfft(spec * np.conj(spec), n=nfft)[:max_lag + 1]
        if ac[0] <= 1e-9:
            continue
        ac /= ac[0]
        region = ac[min_lag:max_lag + 1]
        peak_i = int(np.argmax(region))
        peak_val = float(region[peak_i])
        if peak_val >= 0.42:
            f0 = sr / float(min_lag + peak_i)
            f0s.append(f0)
    if not f0s:
        return 0.0, 0.0
    arr = np.array(f0s, dtype=np.float64)
    return float(np.median(arr)), float(np.percentile(arr, 25))


def _mp3_to_wav_clean(ffmpeg_bin: str, src_mp3: Path, dst_wav: Path, audio_filter: str = CLEAN_VOCAL_FILTER) -> None:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [ffmpeg_bin, "-y", "-i", str(src_mp3), "-af", audio_filter, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(dst_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def _ogg_to_wav(ffmpeg_bin: str, src_ogg: Path, dst_wav: Path) -> None:
    subprocess.run(
        [ffmpeg_bin, "-y", "-i", str(src_ogg), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(dst_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def _measure_duration(ffprobe_bin: str, path: Path) -> float:
    out = subprocess.check_output(
        [ffprobe_bin, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def _list_account_voices_by_name(api_key: str) -> dict[str, str]:
    data = _api_get_json(api_key, "https://api.elevenlabs.io/v1/voices")
    return {str(v.get("name")): str(v.get("voice_id")) for v in data.get("voices", [])}


def _design_and_pick_deepest_nicolas_es(api_key: str, ffmpeg_bin: str) -> tuple[str, float, str]:
    """Rediseña Nicolás Noel ES con prompt de 65 años bajo-barítono y selecciona el F0 más grave/maduro."""
    best: tuple[float, float, str, dict[str, str]] | None = None
    for attempt, spec in enumerate((NICOLAS_ES_DEEP_SPEC, NICOLAS_ES_DEEPER_FALLBACK_SPEC), start=1):
        print(f"[REDESIGN] {spec['voice_name']} intento {attempt} (guidance_scale={4.8 if attempt == 1 else 5.5})...")
        raw = _api_post_json(
            api_key,
            "https://api.elevenlabs.io/v1/text-to-voice/design",
            {
                "model_id": VOICE_DESIGN_MODEL_ID,
                "voice_description": spec["voice_description"],
                "text": spec["sample_text"],
                "loudness": 0.50,
                "guidance_scale": 4.8 if attempt == 1 else 5.5,
            },
            accept="application/json",
            timeout=90,
        )
        previews = json.loads(raw.decode("utf-8")).get("previews", [])
        with tempfile.TemporaryDirectory(prefix="nicolas_deep_") as tmp:
            for idx, prev in enumerate(previews[:3], start=1):
                gen_id = str(prev.get("generated_voice_id") or "")
                audio_b64 = str(prev.get("audio_base_64") or "")
                if not gen_id or not audio_b64:
                    continue
                mp3_p = Path(tmp) / f"c{idx}.mp3"
                wav_p = Path(tmp) / f"c{idx}.wav"
                mp3_p.write_bytes(base64.b64decode(audio_b64))
                _mp3_to_wav_clean(ffmpeg_bin, mp3_p, wav_p)
                f0_med, f0_p25 = _estimate_median_f0_hz(wav_p, fmin=60.0, fmax=220.0)
                print(f"  Cand {idx}: F0_med={f0_med:5.1f} Hz | F0_p25={f0_p25:5.1f} Hz | gen={gen_id[:10]}...")
                if f0_med >= 65.0 and (best is None or f0_med < best[0]):
                    best = (f0_med, f0_p25, gen_id, spec)
        if best is not None and best[0] <= 125.0:
            break
    assert best is not None, "No se obtuvo ninguna candidata válida para Nicolás Noel ES."
    print(f"[PICKED nicolas_es] F0_med={best[0]:.1f} Hz (p25={best[1]:.1f} Hz)")
    return best[2], best[0], best[3]["voice_description"]


def _commit_voice(api_key: str, existing_by_name: dict[str, str], voice_name: str, description: str, gen_id: str, role: str, lang: str) -> str:
    if voice_name in existing_by_name:
        vid = existing_by_name[voice_name]
        print(f"[REUSE] {voice_name} -> {vid}")
        return vid
    raw = _api_post_json(
        api_key,
        "https://api.elevenlabs.io/v1/text-to-voice",
        {
            "voice_name": voice_name,
            "voice_description": description,
            "generated_voice_id": gen_id,
            "labels": {"project": "CP2077_SantaV2077", "role": role, "language": lang},
        },
        accept="application/json",
        timeout=60,
    )
    vid = str(json.loads(raw.decode("utf-8")).get("voice_id") or "")
    assert vid, f"Sin voice_id al crear {voice_name}"
    print(f"[LOCKED] {voice_name} -> {vid}")
    return vid


def redesign_and_lock_all_voices(api_key: str, ffmpeg_bin: str) -> dict[str, Any]:
    _check_subscription_slots(api_key)
    cands = json.loads(CANDIDATES_JSON.read_text(encoding="utf-8"))
    existing_by_name = _list_account_voices_by_name(api_key)
    voices_map: dict[str, Any] = json.loads(CUSTOM_VOICES_JSON.read_text(encoding="utf-8")) if CUSTOM_VOICES_JSON.is_file() else {}
    report: dict[str, Any] = {}

    # 1. Nicolás Noel ES — rediseñado más grave/mayor (solo si no existe ya)
    n_name = NICOLAS_ES_DEEP_SPEC["voice_name"]
    if n_name in existing_by_name:
        n_vid = existing_by_name[n_name]
        print(f"[REUSE] {n_name} -> {n_vid}")
        report["nicolas_es"] = {"voice_id": n_vid, "note": "reused"}
    else:
        gen_id, f0_med, desc = _design_and_pick_deepest_nicolas_es(api_key, ffmpeg_bin)
        n_vid = _commit_voice(api_key, existing_by_name, n_name, desc, gen_id, "nicolas", "es")
        existing_by_name[n_name] = n_vid
        report["nicolas_es"] = {"voice_id": n_vid, "f0_med_hz": round(f0_med, 1)}
    voices_map.setdefault("nicolas", {})["es"] = n_vid

    # 2. Ricky ES — elegir la más expresiva/ágil en rango natural (115–150 Hz)
    for role_key, role, lang, target_f0 in (
        ("ricky_es", "ricky", "es", 130.0),
        ("barbara_es", "barbara", "es", 185.0),
    ):
        entry = cands[role_key]
        vname = entry["voice_name"]
        if vname in existing_by_name:
            vid = existing_by_name[vname]
            print(f"[REUSE] {vname} -> {vid}")
            report[role_key] = {"voice_id": vid, "note": "reused"}
        else:
            scored = []
            for c in entry["candidates"]:
                wp = Path(c["wav"])
                f0_med, f0_p25 = _estimate_median_f0_hz(wp, fmin=75.0, fmax=290.0) if wp.is_file() else (target_f0, target_f0)
                score = abs(f0_med - target_f0)
                print(f"  [{role_key}] Cand {c['index']}: F0_med={f0_med:5.1f} Hz (diff={score:4.1f})")
                scored.append((score, f0_med, c))
            scored.sort(key=lambda t: t[0])
            chosen = scored[0][2]
            print(f"[PICKED {role_key}] Cand {chosen['index']} (F0_med={scored[0][1]:.1f} Hz)")
            vid = _commit_voice(api_key, existing_by_name, vname, entry["voice_description"], chosen["generated_voice_id"], role, lang)
            existing_by_name[vname] = vid
            report[role_key] = {"voice_id": vid, "cand": chosen["index"], "f0_med_hz": round(scored[0][1], 1)}
        voices_map.setdefault(role, {})[lang] = vid

    # 3. Inglés — el usuario confirmó que las tres primeras voces (cand 1) ya sirven
    for role_key, role, lang in (
        ("nicolas_en", "nicolas", "en"),
        ("ricky_en", "ricky", "en"),
        ("barbara_en", "barbara", "en"),
    ):
        entry = cands[role_key]
        vname = entry["voice_name"]
        chosen = next(c for c in entry["candidates"] if int(c["index"]) == 1)
        vid = _commit_voice(api_key, existing_by_name, vname, entry["voice_description"], chosen["generated_voice_id"], role, lang)
        existing_by_name[vname] = vid
        voices_map.setdefault(role, {})[lang] = vid
        report[role_key] = {"voice_id": vid, "cand": 1}

    voices_map["_selection_report"] = report
    CUSTOM_VOICES_JSON.write_text(json.dumps(voices_map, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] {CUSTOM_VOICES_JSON}")

    # Limpiar carpeta temporal de audición múltiple en Escritorio
    if AUDITION_DIR.exists():
        shutil.rmtree(AUDITION_DIR)
        print(f"[CLEAN] Carpeta temporal de audición eliminada: {AUDITION_DIR}")
    return voices_map


def _elevenlabs_tts_mp3(api_key: str, voice_id: str, lang: str, text: str, out_mp3: Path, stability: float) -> None:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    payload = {
        "text": text,
        "model_id": DEFAULT_TTS_MODEL_ID,
        "language_code": lang,
        "voice_settings": {"stability": float(stability)},
    }
    audio_bytes = _api_post_json(api_key, url, payload, accept="audio/mpeg", timeout=90)
    out_mp3.write_bytes(audio_bytes)


def _trim_wav_edges(sig: np.ndarray, sr: int, thr: float = 0.012, pad_ms: float = 25.0) -> np.ndarray:
    if len(sig) == 0:
        return sig
    idx = np.where(np.abs(sig) > thr)[0]
    if len(idx) == 0:
        return sig
    pad = int(sr * pad_ms / 1000.0)
    i0 = max(0, int(idx[0]) - pad)
    i1 = min(len(sig), int(idx[-1]) + pad)
    return sig[i0:i1]


def _read_wav_f32(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() == 44100 and wf.getnchannels() == 1
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def _write_wav_i16(path: Path, sig: np.ndarray, sr: int = 44100) -> None:
    pcm = np.clip(sig * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _synth_one_line(
    api_key: str,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    sfx_wav: Path,
    voice_id: str,
    lang: str,
    tts_text: str,
    dst_ogg: Path,
    stability: float,
    mode: str,
    force: bool,
) -> tuple[str, float]:
    if not force and dst_ogg.is_file() and dst_ogg.stat().st_size > 2048:
        return dst_ogg.name, _measure_duration(ffprobe_bin, dst_ogg)

    dst_ogg.parent.mkdir(parents=True, exist_ok=True)
    af = PA_SPEAKER_FILTER if mode == "pa_speaker" else CLEAN_VOCAL_FILTER
    with tempfile.TemporaryDirectory(prefix="santa_tts_") as tmp:
        tmp_dir = Path(tmp)
        if "{{CASCABEL}}" in tts_text:
            parts = tts_text.split("{{CASCABEL}}")
            sfx_sig = _read_wav_f32(sfx_wav)
            gap = np.zeros(int(44100 * 0.025), dtype=np.float32)
            chunks: list[np.ndarray] = []
            # Extraer etiqueta expresiva inicial si existe para conservar emoción tras el cascabel
            tag_m = re.match(r"^(\[[a-z]+\]\s*)", tts_text)
            lead_tag = tag_m.group(1) if tag_m else ""
            for p_idx, part in enumerate(parts):
                p_clean = part.strip()
                if p_clean:
                    if p_idx > 0 and lead_tag and not p_clean.startswith("["):
                        p_clean = lead_tag + p_clean
                    mp3_p = tmp_dir / f"p{p_idx}.mp3"
                    wav_p = tmp_dir / f"p{p_idx}.wav"
                    _elevenlabs_tts_mp3(api_key, voice_id, lang, p_clean, mp3_p, stability)
                    _mp3_to_wav_clean(ffmpeg_bin, mp3_p, wav_p, audio_filter="anull")
                    chunks.append(_trim_wav_edges(_read_wav_f32(wav_p), 44100))
                if p_idx < len(parts) - 1:
                    chunks.append(gap)
                    chunks.append(sfx_sig * 0.90)
                    chunks.append(gap)
            joined = np.concatenate(chunks)
            raw_wav = tmp_dir / "joined.wav"
            _write_wav_i16(raw_wav, joined)
        else:
            mp3_p = tmp_dir / "raw.mp3"
            raw_wav = tmp_dir / "raw.wav"
            _elevenlabs_tts_mp3(api_key, voice_id, lang, tts_text, mp3_p, stability)
            _mp3_to_wav_clean(ffmpeg_bin, mp3_p, raw_wav, audio_filter="anull")

        subprocess.run(
            [ffmpeg_bin, "-y", "-i", str(raw_wav), "-af", af, "-ar", "44100", "-ac", "1", "-c:a", "libvorbis", "-q:a", "5", str(dst_ogg)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    return dst_ogg.name, _measure_duration(ffprobe_bin, dst_ogg)


def _ensure_v_en_voices(api_key: str, voices_map: dict[str, Any]) -> None:
    """Fija las voces canónicas V ES y diseña/bloquea CP2077_V_Fem_EN / CP2077_V_Male_EN de forma idempotente."""
    changed = False
    for role, es_id in CANONICAL_V_ES_VOICES.items():
        if voices_map.setdefault(role, {}).get("es") != es_id:
            voices_map[role]["es"] = es_id
            changed = True

    existing_by_name = _list_account_voices_by_name(api_key)
    for spec in V_EN_DESIGN_SPECS:
        role = spec["role"]
        vname = spec["voice_name"]
        cur_en = str(voices_map.get(role, {}).get("en") or "").strip()
        if cur_en and cur_en in existing_by_name.values():
            print(f"[V EN OK] {role}:en ({vname}) ya fijada -> {cur_en}")
            continue
        if vname in existing_by_name:
            vid = existing_by_name[vname]
            voices_map.setdefault(role, {})["en"] = vid
            changed = True
            print(f"[V EN REUSE] {role}:en ({vname}) -> {vid}")
            continue
        print(f"[V EN DESIGN] {vname} (eleven_ttv_v3)...")
        raw = _api_post_json(
            api_key,
            "https://api.elevenlabs.io/v1/text-to-voice/design",
            {
                "model_id": VOICE_DESIGN_MODEL_ID,
                "voice_description": spec["voice_description"],
                "text": spec["sample_text"],
                "loudness": 0.50,
                "guidance_scale": 4.8,
            },
            accept="application/json",
            timeout=90,
        )
        previews = [p for p in json.loads(raw.decode("utf-8")).get("previews", []) if p.get("generated_voice_id")]
        if not previews:
            raise RuntimeError(f"Sin previews de ElevenLabs para {vname}")
        gen_id = str(previews[0]["generated_voice_id"])
        create_raw = _api_post_json(
            api_key,
            "https://api.elevenlabs.io/v1/text-to-voice",
            {
                "voice_name": vname,
                "voice_description": spec["voice_description"],
                "generated_voice_id": gen_id,
                "labels": {"project": "CP2077_SantaV2077", "role": role, "language": "en"},
            },
            accept="application/json",
            timeout=90,
        )
        vid = str(json.loads(create_raw.decode("utf-8")).get("voice_id") or "").strip()
        if not vid:
            raise RuntimeError(f"ElevenLabs no devolvió voice_id para {vname}")
        voices_map.setdefault(role, {})["en"] = vid
        changed = True
        print(f"[V EN LOCKED] {role}:en ({vname}) -> {vid}")
    if changed:
        CUSTOM_VOICES_JSON.write_text(json.dumps(voices_map, indent=2, ensure_ascii=False), encoding="utf-8")


def write_audioware_yaml() -> None:
    doc: dict[str, Any] = {
        "version": "1.0.0",
        "sfx": {
            "santa_sfx_cascabel": {
                "file": "./audio/sfx/santa_sfx_cascabel.ogg",
            }
        },
        "music": {
            "santa_carol_01": {
                "file": "./audio/music/santa_carol_01.ogg",
            },
            "santa_carol_02": {
                "file": "./audio/music/santa_carol_02.ogg",
            },
            "santa_carol_03": {
                "file": "./audio/music/santa_carol_03.ogg",
            },
            "santa_carol_04": {
                "file": "./audio/music/santa_carol_04.ogg",
            },
        },
        "voices": {},
    }
    voices = doc["voices"]
    for row in SANTA_LINES:
        lid = str(row["id"])
        spk = str(row["speaker"])
        es_sub = str(row["es_sub"])
        en_sub = str(row["en_sub"])
        ev_map: dict[str, Any] = {}
        for loc in AUDIOWARE_ACTIVE_LOCALES:
            lang_dir = "es" if loc in ("es-es", "es-mx") else "en"
            sub = es_sub if lang_dir == "es" else en_sub
            if spk == "v":
                ev_map[loc] = {
                    "fem": {"file": f"./audio/{lang_dir}/{lid}_fem.ogg", "subtitle": sub},
                    "male": {"file": f"./audio/{lang_dir}/{lid}_male.ogg", "subtitle": sub},
                }
            else:
                ev_map[loc] = {"file": f"./audio/{lang_dir}/{lid}.ogg", "subtitle": sub}
        voices[lid] = ev_map
    MANIFEST_YAML.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_YAML.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"[YAML OK] {MANIFEST_YAML} ({len(SANTA_LINES)} voices x {len(AUDIOWARE_ACTIVE_LOCALES)} locales + SFX)")


def synth_all(api_key: str, ffmpeg_bin: str, ffprobe_bin: str, force: bool = False) -> None:
    # 1. Validador fonético previo obligatorio sobre TODAS las líneas (0 créditos si hay fallo)
    for row in SANTA_LINES:
        _check_phonetics(str(row["es_tts"]), "es", f"{row['id']}:es")
        _check_phonetics(str(row["en_tts"]), "en", f"{row['id']}:en")
    print(f"[FONÉTICA OK] {len(SANTA_LINES) * 2}/{len(SANTA_LINES) * 2} líneas validadas antes de consumir créditos.")

    _check_subscription_slots(api_key)
    voices_map = json.loads(CUSTOM_VOICES_JSON.read_text(encoding="utf-8"))
    _ensure_v_en_voices(api_key, voices_map)
    sfx_ogg = AUDIO_SFX_DIR / "santa_sfx_cascabel.ogg"
    assert sfx_ogg.is_file(), f"Falta {sfx_ogg}"

    with tempfile.TemporaryDirectory(prefix="santa_sfx_") as sfx_tmp:
        sfx_wav = Path(sfx_tmp) / "cascabel.wav"
        _ogg_to_wav(ffmpeg_bin, sfx_ogg, sfx_wav)

        tasks = []
        for row in SANTA_LINES:
            lid = str(row["id"])
            spk = str(row["speaker"])
            mode = str(row["mode"])
            stab = float(row["stability"])
            for lang, out_dir, tts_key in (
                ("es", AUDIO_ES_DIR, "es_tts"),
                ("en", AUDIO_EN_DIR, "en_tts"),
            ):
                if spk == "v":
                    tasks.append((str(voices_map["v_fem"][lang]), lang, str(row[tts_key]), out_dir / f"{lid}_fem.ogg", stab, mode))
                    tasks.append((str(voices_map["v_male"][lang]), lang, str(row[tts_key]), out_dir / f"{lid}_male.ogg", stab, mode))
                else:
                    vid = str(voices_map[spk][lang])
                    tasks.append((vid, lang, str(row[tts_key]), out_dir / f"{lid}.ogg", stab, mode))

        durations: dict[str, float] = {"sfx/santa_sfx_cascabel.ogg": round(_measure_duration(ffprobe_bin, sfx_ogg), 3)}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futs = {
                pool.submit(_synth_one_line, api_key, ffmpeg_bin, ffprobe_bin, sfx_wav, vid, lang, txt, dst, stab, mode, force): (lang, dst.name)
                for vid, lang, txt, dst, stab, mode in tasks
            }
            done = 0
            for fut in concurrent.futures.as_completed(futs):
                lang, fname = futs[fut]
                _name, dur = fut.result()
                durations[f"{lang}/{fname}"] = round(dur, 3)
                done += 1
                if done % 15 == 0 or done == len(tasks):
                    print(f"  [TTS {done}/{len(tasks)}] {lang}/{fname} -> {dur:.2f}s")

    DURATIONS_JSON.write_text(json.dumps(dict(sorted(durations.items())), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DURATIONS OK] {DURATIONS_JSON} ({len(durations)} archivos)")
    write_audioware_yaml()


def main() -> None:
    parser = argparse.ArgumentParser(description="Voces precisas y síntesis ES/EN para S.A.N.T.A. v2.077")
    parser.add_argument("--redesign-and-lock", action="store_true", help="Rediseña Nicolás Noel ES más grave/mayor y fija las 6 voces")
    parser.add_argument("--synth-all", action="store_true", help="Sintetiza las 90 líneas ES/EN + YAML Audioware")
    parser.add_argument("--write-yaml-only", action="store_true", help="Regenera únicamente SantaV2077.yaml sin API ni ffmpeg")
    parser.add_argument("--validate-only", action="store_true", help="Valida fonética ES/EN de todas las líneas sin consumir créditos")
    parser.add_argument("--force", action="store_true", help="Sobrescribe .ogg existentes")
    args = parser.parse_args()

    if args.validate_only:
        for row in SANTA_LINES:
            _check_phonetics(str(row["es_tts"]), "es", f"{row['id']}:es")
            _check_phonetics(str(row["en_tts"]), "en", f"{row['id']}:en")
        print(f"[FONÉTICA OK] {len(SANTA_LINES) * 2}/{len(SANTA_LINES) * 2} líneas validadas.")
        return

    if args.write_yaml_only:
        write_audioware_yaml()
        return

    api_key = cfg.load_env_var("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("No se encontró ELEVENLABS_API_KEY vía cp2077_config.load_env_var.")
    ffmpeg_bin = _find_bin("ffmpeg")
    ffprobe_bin = _find_bin("ffprobe")

    if args.redesign_and_lock:
        redesign_and_lock_all_voices(api_key, ffmpeg_bin)
    if args.synth_all:
        synth_all(api_key, ffmpeg_bin, ffprobe_bin, force=args.force)


if __name__ == "__main__":
    main()
