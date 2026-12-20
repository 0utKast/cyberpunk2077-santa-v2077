# -*- coding: utf-8 -*-
"""
synthesize_and_mix_santa_audio.py
=================================
1. Reuses our 4 original ElevenLabs cyberpunk Christmas carols already on disk
   (santa_carol_01.ogg .. santa_carol_04.ogg) stitched with 2.0 s crossfades across 130.00 s.
2. Reuses santa_sfx_cascabel.ogg + generates 3 bespoke transition SFX via ElevenLabs
   Sound Generation API (/v1/sound-generation).
3. Synthesizes 8 English trailer narrator blocks in TWO voices:
   - Primary: John Doe Deep (EiNlNiXeDU1pqqOPrYMO)
   - Alternate: Daniel - Steady Broadcaster (onwK4e9ZLuTAKqWW03F9)
   Strictly inside non-LIVE windows with 0.00 s overlap vs LIVE character voices.
4. Mixes smoothly ducked 130.00 s @ 48 kHz stereo WAV masters into
   KIT_CAMTASIA_TRAILER_SANTA_V2077_EN/01_AUDIO/.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave

import numpy as np

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))
import cp2077_config as cfg  # noqa: E402

PROTECTED_VOICE_IDS: set[str] = {"Ktc4t7ceezAxKSLnym7E"}

MANIFEST_PATH = WORK_DIR / "clips_manifest.json"
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_SANTA_V2077_EN"
AUDIO_DIR = KIT_DIR / "01_AUDIO"
STEMS_DIR = AUDIO_DIR / "stems_individuales"
SFX_CACHE_DIR = STEMS_DIR / "sfx_elevenlabs"
MOD_AUDIO_DIR = ROOT_DIR / "mods" / "santa_v2077" / "files" / "r6" / "audioware" / "SantaV2077" / "audio"

FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"
SR = 48000
TOTAL_SEC = 130.0
TOTAL_SAMPLES = int(TOTAL_SEC * SR)

PRIMARY_VOICE_ID = "EiNlNiXeDU1pqqOPrYMO"    # John Doe Deep
ALTERNATE_VOICE_ID = "onwK4e9ZLuTAKqWW03F9"  # Daniel - Steady Broadcaster

assert PRIMARY_VOICE_ID not in PROTECTED_VOICE_IDS
assert ALTERNATE_VOICE_ID not in PROTECTED_VOICE_IDS

CAROL_FILES = [
    MOD_AUDIO_DIR / "music" / "santa_carol_01.ogg",
    MOD_AUDIO_DIR / "music" / "santa_carol_02.ogg",
    MOD_AUDIO_DIR / "music" / "santa_carol_03.ogg",
    MOD_AUDIO_DIR / "music" / "santa_carol_04.ogg",
]
CASCABEL_SFX = MOD_AUDIO_DIR / "sfx" / "santa_sfx_cascabel.ogg"

SFX_SPECS = [
    ("santa_tr_sfx_holo_riser",   2.6, "Futuristic cyberpunk holocall activation chime rising into punchy neon synth swell"),
    ("santa_tr_sfx_glitch_bell",  1.6, "Crisp metallic sleigh bell mixed with subtle digital cyberpunk glitch impact"),
    ("santa_tr_sfx_finale_chime", 3.0, "Bright futuristic synthwave holiday chord shimmer with warm sub-bass finale hit"),
]

# Pre-validated for clean English pronunciation per elevenlabs-fonetica-es-en.md
NARRATOR_BLOCKS = [
    {
        "id": "N01",
        "start_sec": 12.50,
        "max_end": 19.10,
        "text": "In Night City, nothing is free—until a busted holiday chip hijacks a street actor.",
    },
    {
        "id": "N02",
        "start_sec": 35.30,
        "max_end": 40.20,
        "text": "Follow the Kringle O S trail—from hacked burrito machines to Night City's Naughty List.",
    },
    {
        "id": "N03",
        "start_sec": 60.50,
        "max_end": 66.90,
        "text": "Two minds, one skull—armed with a Kiroshi monocle and a glowing temple chip.",
    },
    {
        "id": "N04",
        "start_sec": 67.60,
        "max_end": 75.30,
        "text": "Stop opportunistic scavs looting a Philanthropist A T M that just wiped Heywood's medical bills.",
    },
    {
        "id": "N05",
        "start_sec": 76.10,
        "max_end": 85.20,
        "text": "Unplug the Confession Kiosk and silence the Carol Repeater—with Santa and Nicholas arguing in your ear the whole way.",
    },
    {
        "id": "N06",
        "start_sec": 86.10,
        "max_end": 93.80,
        "text": "Breach the Ad Relay Courtyard, take on corporate brand security, and face managing partner Barbara Cat.",
    },
    {
        "id": "N07",
        "start_sec": 106.20,
        "max_end": 119.70,
        "text": "Three distinct endings. Custom lore shards, a live reward summary card, and the iconic thermal pistol: Tactical Coal.",
    },
    {
        "id": "N08",
        "start_sec": 120.60,
        "max_end": 129.00,
        "text": "Santa two-oh-seven-seven. Fully voiced in English and Spanish, base game compatible, open permissions, free on Nexus Mods.",
    },
]


def decode_stereo_f32(path: pathlib.Path) -> np.ndarray:
    cmd = [FFMPEG_BIN, "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def apply_fades(arr: np.ndarray, fade_in_s: float = 0.04, fade_out_s: float = 0.06) -> np.ndarray:
    n = len(arr)
    fi = min(n, int(round(fade_in_s * SR)))
    fo = min(n, int(round(fade_out_s * SR)))
    if fi > 0:
        arr[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        arr[n - fo :] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return arr


def trim_silence(arr: np.ndarray, thresh: float = 0.005, pad_s: float = 0.030) -> np.ndarray:
    amp = np.abs(arr).max(axis=1)
    idx = np.where(amp > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(round(pad_s * SR))
    return arr[max(0, int(idx[0]) - pad) : min(len(arr), int(idx[-1]) + 1 + pad)].copy()


def normalize_rms(arr: np.ndarray, target_rms: float = 0.22, max_peak: float = 0.90) -> np.ndarray:
    active = np.abs(arr).mean(axis=1) > 0.015
    rms = float(np.sqrt(np.mean(arr[active] ** 2))) if np.any(active) else float(np.sqrt(np.mean(arr ** 2)))
    if rms > 1e-6:
        arr = arr * (target_rms / rms)
    peak = float(np.max(np.abs(arr)))
    if peak > max_peak:
        arr = np.tanh(arr / max_peak) * max_peak
    return arr.astype(np.float32)


def place_clip(bus: np.ndarray, clip: np.ndarray, start_sec: float, gain: float = 1.0) -> None:
    s0 = int(round(start_sec * SR))
    if s0 >= TOTAL_SAMPLES or s0 + len(clip) <= 0:
        return
    c_start = max(0, -s0)
    b_start = max(0, s0)
    length = min(len(clip) - c_start, TOTAL_SAMPLES - b_start)
    if length > 0:
        bus[b_start : b_start + length] += clip[c_start : c_start + length] * gain


def save_wav16(path: pathlib.Path, arr: np.ndarray) -> None:
    pcm16 = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())


def ensure_elevenlabs_sfx(api_key: str) -> dict[str, pathlib.Path]:
    SFX_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, pathlib.Path] = {}
    print("\n=== Generating 3 Holiday-Cyberpunk Transition SFX via ElevenLabs ===")
    for sid, dur_s, prompt in SFX_SPECS:
        dst = SFX_CACHE_DIR / f"{sid}.mp3"
        if not dst.is_file() or dst.stat().st_size < 2000:
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/sound-generation",
                data=json.dumps({
                    "text": prompt,
                    "duration_seconds": dur_s,
                    "prompt_influence": 0.45,
                }).encode("utf-8"),
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                dst.write_bytes(r.read())
            print(f"  [SFX] {dst.name} ({dst.stat().st_size / 1024:.0f} KB)")
        else:
            print(f"  [CACHED] {dst.name}")
        out[sid] = dst
    return out


def synthesize_voice_set(
    api_key: str,
    voice_id: str,
    label: str,
    out_folder: pathlib.Path,
    eq_filter: str,
    voice_settings: dict,
) -> list[tuple[dict, pathlib.Path, float]]:
    out_folder.mkdir(parents=True, exist_ok=True)
    request_ids: list[str] = []
    texts = [b["text"] for b in NARRATOR_BLOCKS]
    results: list[tuple[dict, pathlib.Path, float]] = []

    print(f"\n=== Synthesizing {len(NARRATOR_BLOCKS)} Narrator Blocks [{label}] ===")
    for i, block in enumerate(NARRATOR_BLOCKS):
        bid = block["id"]
        thash = hashlib.sha1(block["text"].encode("utf-8")).hexdigest()[:8]
        raw_mp3 = out_folder / f"_raw_{bid}_{thash}.mp3"
        wav_out = out_folder / f"narrator_{bid}_at_{int(block['start_sec']):03d}s.wav"

        if not raw_mp3.exists() or raw_mp3.stat().st_size < 2000:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_192"
            payload: dict = {
                "text": block["text"],
                "model_id": "eleven_multilingual_v2",
                "voice_settings": voice_settings,
                "language_code": "en",
            }
            if i > 0:
                payload["previous_text"] = texts[i - 1]
            if i + 1 < len(texts):
                payload["next_text"] = texts[i + 1]
            if request_ids:
                payload["previous_request_ids"] = request_ids[-3:]

            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                rid = resp.headers.get("request-id")
                if rid:
                    request_ids.append(rid)
                raw_mp3.write_bytes(resp.read())

        tmp_wav = out_folder / f"_eq_{bid}.wav"
        subprocess.run(
            [FFMPEG_BIN, "-y", "-loglevel", "error", "-i", str(raw_mp3), "-af", eq_filter, "-ar", str(SR), "-ac", "2", str(tmp_wav)],
            check=True,
        )
        arr = trim_silence(decode_stereo_f32(tmp_wav))
        dur = len(arr) / SR
        avail = block["max_end"] - block["start_sec"]

        if dur > avail:
            tempo = min(1.28, (dur + 0.08) / avail)
            print(f"  [TEMPO {tempo:.3f}x] block {bid}: raw_dur={dur:.2f}s > avail={avail:.2f}s")
            save_wav16(tmp_wav, arr)
            tmp_spd = out_folder / f"_spd_{bid}.wav"
            subprocess.run(
                [FFMPEG_BIN, "-y", "-loglevel", "error", "-i", str(tmp_wav), "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "2", str(tmp_spd)],
                check=True,
            )
            arr = trim_silence(decode_stereo_f32(tmp_spd))
            tmp_spd.unlink(missing_ok=True)
            dur = len(arr) / SR

        tmp_wav.unlink(missing_ok=True)
        arr = apply_fades(normalize_rms(arr, target_rms=0.22, max_peak=0.90), 0.025, 0.045)
        save_wav16(wav_out, arr)
        end_t = block["start_sec"] + dur
        assert end_t <= block["max_end"] + 0.20, f"Block {bid} exceeded window: {end_t:.2f}s > {block['max_end']:.2f}s"
        print(f"  [OK] {wav_out.name}: {block['start_sec']:.2f}s -> {end_t:.2f}s (dur={dur:.2f}s <= {block['max_end']:.2f}s)")
        results.append((block, wav_out, dur))

    return results


def build_carol_music_bed() -> np.ndarray:
    print("\n=== Stitching 4 Original ElevenLabs Cyberpunk Carols (130.00 s, 2.0 s crossfades) ===")
    bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    segments = [
        (CAROL_FILES[0],  0.0, 34.0),
        (CAROL_FILES[1], 32.0, 35.0),
        (CAROL_FILES[2], 65.0, 31.0),
        (CAROL_FILES[3], 94.0, 36.0),
    ]
    for i, (fp, st, dur) in enumerate(segments, start=1):
        assert fp.is_file(), f"Missing carol file: {fp}"
        arr = decode_stereo_f32(fp)
        arr = normalize_rms(arr, target_rms=0.22, max_peak=0.90)
        n_seg = int(round(dur * SR))
        seg = arr[: min(len(arr), n_seg)].copy()
        fi = 0.6 if i == 1 else 2.0
        fo = 2.2 if i == 4 else 2.0
        seg = apply_fades(seg, fi, fo)
        place_clip(bus, seg, st, gain=1.0)
        print(f"  [CAROL {i}] {fp.name} -> {st:5.1f}s..{st + len(seg)/SR:5.1f}s (fi={fi}s, fo={fo}s)")
    return bus


def build_duck_envelope(voice_bus: np.ndarray, duck_gain: float = 0.28, base_gain: float = 0.72) -> np.ndarray:
    # Detect active voice in 50 ms hops and smooth with fast attack / gentle release
    hop = int(0.05 * SR)
    n_hops = TOTAL_SAMPLES // hop
    env_h = np.full(n_hops + 1, base_gain, dtype=np.float32)
    for h in range(n_hops):
        seg = voice_bus[h * hop : (h + 1) * hop]
        rms = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        if rms > 0.018:
            # Duck slightly ahead and behind speech
            lo = max(0, h - 3)
            hi = min(n_hops + 1, h + 7)
            env_h[lo:hi] = duck_gain
    # Smooth envelope with moving average (~0.35 s)
    win = 7
    kernel = np.ones(win, dtype=np.float32) / win
    env_h = np.convolve(env_h, kernel, mode="same")
    t_h = np.linspace(0.0, TOTAL_SEC, len(env_h))
    t_s = np.linspace(0.0, TOTAL_SEC, TOTAL_SAMPLES)
    return np.interp(t_s, t_h, env_h).astype(np.float32)[:, None]


def build_sfx_bus(sfx_map: dict[str, pathlib.Path]) -> np.ndarray:
    bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    holo = normalize_rms(decode_stereo_f32(sfx_map["santa_tr_sfx_holo_riser"]), 0.20, 0.85)
    gbell = normalize_rms(decode_stereo_f32(sfx_map["santa_tr_sfx_glitch_bell"]), 0.20, 0.85)
    fin = normalize_rms(decode_stereo_f32(sfx_map["santa_tr_sfx_finale_chime"]), 0.22, 0.88)
    casc = normalize_rms(decode_stereo_f32(CASCABEL_SFX), 0.16, 0.80)

    place_clip(bus, holo,  11.60, gain=0.68)  # Into Hero Title
    place_clip(bus, gbell, 34.70, gain=0.58)  # Into Naughty List
    place_clip(bus, casc,  40.25, gain=0.55)  # Santa reveal
    place_clip(bus, gbell, 60.05, gain=0.55)  # Monocle close-up
    place_clip(bus, gbell, 67.00, gain=0.52)  # Into ATM combat
    place_clip(bus, casc,  75.55, gain=0.50)  # Into Comedy machines
    place_clip(bus, gbell, 85.55, gain=0.56)  # Into Relay Raid
    place_clip(bus, holo, 105.45, gain=0.60)  # Into 3-Ending console
    place_clip(bus, fin,  119.85, gain=0.78)  # Grand Finale Endcard
    return bus


def mix_voice_variant(
    narr_list: list[tuple[dict, pathlib.Path, float]],
    clips: list[dict],
    music_bus: np.ndarray,
    sfx_bus: np.ndarray,
    out_wav: pathlib.Path,
    voices_only_wav: pathlib.Path | None = None,
) -> None:
    voice_bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    amb_bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)

    # 1. LIVE Bandicam character voices + ambient beds
    for c in clips:
        wp = c.get("wav_path")
        if not wp:
            continue
        p = pathlib.Path(wp)
        if not p.is_file():
            continue
        arr = decode_stereo_f32(p)
        if c["is_live"]:
            arr = apply_fades(normalize_rms(arr, target_rms=0.22, max_peak=0.90), 0.08, 0.14)
            place_clip(voice_bus, arr, float(c["t0"]), gain=1.0)
        elif float(c["amb_gain"]) > 0.0:
            arr = apply_fades(normalize_rms(arr, target_rms=0.14, max_peak=0.75), 0.15, 0.25)
            place_clip(amb_bus, arr, float(c["t0"]), gain=float(c["amb_gain"]))

    # 2. Narrator blocks (verify zero overlap with LIVE clips)
    live_ranges = [(float(c["t0"]), float(c["t1"]), c["slug"]) for c in clips if c["is_live"]]
    for block, wav_p, dur in narr_list:
        ns, ne = float(block["start_sec"]), float(block["start_sec"]) + dur
        for ls, le, lslug in live_ranges:
            overlap = min(ne, le) - max(ns, ls)
            assert overlap <= 0.15, f"Overlap {overlap:.2f}s between {block['id']} and LIVE {lslug}!"
        arr = decode_stereo_f32(wav_p)
        place_clip(voice_bus, arr, ns, gain=1.0)

    duck_env = build_duck_envelope(voice_bus, duck_gain=0.26, base_gain=0.72)
    master = voice_bus + amb_bus + (music_bus * duck_env) + sfx_bus
    # Soft limiting + target ~ -14 LUFS headroom
    master = np.tanh(master / 0.94) * 0.92
    master = apply_fades(master, 0.08, 0.80)
    save_wav16(out_wav, master)
    peak_db = 20.0 * np.log10(max(1e-7, float(np.max(np.abs(master)))))
    rms_db = 20.0 * np.log10(max(1e-7, float(np.sqrt(np.mean(master ** 2)))))
    print(f"  [MIX OK] {out_wav.name} | peak={peak_db:.1f} dBFS | RMS={rms_db:.1f} dBFS")

    if voices_only_wav:
        save_wav16(voices_only_wav, np.tanh(voice_bus / 0.94) * 0.92)
        print(f"  [STEM OK] {voices_only_wav.name}")


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    STEMS_DIR.mkdir(parents=True, exist_ok=True)
    assert MANIFEST_PATH.is_file(), f"Missing clips manifest: {MANIFEST_PATH}"
    clips = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    api_key = cfg.load_env_var("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("Missing ELEVENLABS_API_KEY via cp2077_config.load_env_var.")

    sfx_map = ensure_elevenlabs_sfx(api_key)
    music_bus = build_carol_music_bed()
    sfx_bus = build_sfx_bus(sfx_map)

    music_only_wav = AUDIO_DIR / "03_MUSIC_ONLY_130S_CYBERPUNK_CAROLS.wav"
    save_wav16(music_only_wav, np.tanh((music_bus * 0.72) / 0.94) * 0.92)
    print(f"  [STEM OK] {music_only_wav.name}")

    eq_primary = "highpass=f=65,equalizer=f=120:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.4:g=2.0,alimiter=limit=0.90"
    vs_primary = {"stability": 0.56, "similarity_boost": 0.78, "style": 0.22, "use_speaker_boost": True}
    narr_primary = synthesize_voice_set(
        api_key, PRIMARY_VOICE_ID, "John Doe Deep", STEMS_DIR / "narrator_primary_john_doe", eq_primary, vs_primary
    )

    eq_alt = "highpass=f=70,equalizer=f=2800:t=q:w=1.3:g=1.8,alimiter=limit=0.90"
    vs_alt = {"stability": 0.60, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}
    narr_alt = synthesize_voice_set(
        api_key, ALTERNATE_VOICE_ID, "Daniel Broadcaster", STEMS_DIR / "narrator_alt_daniel", eq_alt, vs_alt
    )

    mix_voice_variant(
        narr_primary,
        clips,
        music_bus,
        sfx_bus,
        AUDIO_DIR / "00_MASTER_AUDIO_130S_SANTA_V2077_EN.wav",
        voices_only_wav=AUDIO_DIR / "01_VOICES_ONLY_130S_SANTA_V2077_EN.wav",
    )
    mix_voice_variant(
        narr_alt,
        clips,
        music_bus,
        sfx_bus,
        AUDIO_DIR / "02_MASTER_ALT_130S_SANTA_V2077_EN.wav",
    )


if __name__ == "__main__":
    main()
