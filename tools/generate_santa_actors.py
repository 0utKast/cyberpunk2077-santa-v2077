# -*- coding: utf-8 -*-
"""
generate_santa_actors.py — Generador autónomo de actores vivos, lip-sync JALI 30 FPS,
Workspots multi-gesto y props para «S.A.N.T.A. v2.077» (100 % Juego Base 2.x, 0 ep1):

  wolvenkit_src/archive/santa_v2077/
    animgraphs/santa_ricky_sermo.animgraph        (man_average_sermo + AnimFeature_SantaLipSync)
    animations/santa_ricky_lipsync.anims          (11 líneas ES de Ricky Goya)
    animations/santa_ricky_lipsync_db.csv         (Bank 1 lookup CSV)
    characters/santa_ricky.app                    (Única apariencia "default" desde corporat_ma_02)
    characters/santa_ricky.ent                    (Entidad vinculada a santa_ricky.app)
    workspots/santa_ricky_loop.workspot           (8 idles + 12 gestos masculinos calmados)
    entities/santa_ws_ricky.ent                   (Ancla gameObject invisible)

    animgraphs/santa_nicolas_sermo.animgraph      (man_fat_sermo + AnimFeature_SantaLipSync)
    animations/santa_nicolas_lipsync.anims        (13 líneas ES presenciales de Nicolás/S.A.N.T.A.)
    animations/santa_nicolas_lipsync_db.csv       (Bank 1 lookup CSV)
    workspots/santa_nicolas_loop.workspot         (man_fat.rig + clips reales 2h_on_hip)
    entities/santa_ws_nicolas.ent                 (Ancla gameObject invisible)

    entities/santa_holo_record_lights.ent         (Luz key + rim para Estudio de Videollamada)
    entities/santa_prop_terminal.ent              (Terminal físico Pista 2 lejos de expendedoras)

  wolvenkit_src/archive/dev_santa_cp2077/characters/
    santa_claus.app                               (Copia parcheada de v0.9.13 -> santa_nicolas_sermo)
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "scripts"))
sys.path.insert(0, str(MOD_ROOT / "tools"))
sys.path.insert(0, str(WORKSPACE_ROOT / "mods" / "project_icarus" / "tools"))

import cp2077_jali_lipsync as jali  # noqa: E402
import generate_icarus_dante_assets as idante  # noqa: E402
import generate_icarus_salgado_studio as salgado_gen  # noqa: E402
from santa_lines_data import SANTA_LINES  # noqa: E402

WK_CLI = salgado_gen.WOLVENKIT_CLI
CONTENT_DIR = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content")
GAMEDATA_ARC = salgado_gen.GAMEDATA_ARC
APP_ARC = salgado_gen.APP_ARC
ANIM_ARC = salgado_gen.ANIM_ARC
MEM_RES_ARC = salgado_gen.MEM_RES_ARC

AUDIO_ES_DIR = MOD_ROOT / "files" / "r6" / "audioware" / "SantaV2077" / "audio" / "es"
ARCH_ROOT = MOD_ROOT / "wolvenkit_src" / "archive"
OUT_SANTA_DIR = ARCH_ROOT / "santa_v2077"
OUT_AG_DIR = OUT_SANTA_DIR / "animgraphs"
OUT_ANIM_DIR = OUT_SANTA_DIR / "animations"
OUT_CHAR_DIR = OUT_SANTA_DIR / "characters"
OUT_ENT_DIR = OUT_SANTA_DIR / "entities"
OUT_WS_DIR = OUT_SANTA_DIR / "workspots"
OUT_SANTA3D_CHAR_DIR = ARCH_ROOT / "dev_santa_cp2077" / "characters"

SRC_SANTA_APP = WORKSPACE_ROOT / "mods" / "dev_santa_cp2077" / "pack_stage" / "dev_santa_cp2077" / "characters" / "santa_claus.app"

# Depot paths — Ricky Goya (corporat_ma_02, distinto de René=corporat_ma_06 y Dante=faction_kiji_01)
RICKY_SRC_APP = "corporat_ma_02"
RICKY_RIG_DEPOT = "base\\characters\\head\\ma\\h0_054_ma_b__middle\\h0_054_ma_b__middle_skeleton.rig"
RICKY_AG_DEPOT = "santa_v2077\\animgraphs\\santa_ricky_sermo.animgraph"
RICKY_LIP_DEPOT = "santa_v2077\\animations\\santa_ricky_lipsync.anims"
RICKY_CSV_DEPOT = "santa_v2077\\animations\\santa_ricky_lipsync_db.csv"
RICKY_APP_DEPOT = "santa_v2077\\characters\\santa_ricky.app"
RICKY_ENT_DEPOT = "santa_v2077\\characters\\santa_ricky.ent"
RICKY_WS_DEPOT = "santa_v2077\\workspots\\santa_ricky_loop.workspot"
RICKY_WS_ANCHOR_DEPOT = "santa_v2077\\entities\\santa_ws_ricky.ent"
RICKY_SIDES_ANIMS = "base\\animations\\npc\\generic_characters\\male_average\\interactive_scene\\generic_male_average__stand__2h_on_sides__01.anims"

# Depot paths — Nicolás Noel / S.A.N.T.A. v2.077 (man_fat_sermo + man_fat.rig)
NICOLAS_RIG_DEPOT = "base\\characters\\head\\mf\\h0_020_mf_c__middle\\h0_020_mf_c__middle_skeleton.rig"
NICOLAS_BODY_RIG = "base\\characters\\base_entities\\man_fat\\man_fat.rig"
NICOLAS_AG_DEPOT = "santa_v2077\\animgraphs\\santa_nicolas_sermo.animgraph"
NICOLAS_LIP_DEPOT = "santa_v2077\\animations\\santa_nicolas_lipsync.anims"
NICOLAS_CSV_DEPOT = "santa_v2077\\animations\\santa_nicolas_lipsync_db.csv"
NICOLAS_APP_DEPOT = "dev_santa_cp2077\\characters\\santa_claus.app"
NICOLAS_WS_DEPOT = "santa_v2077\\workspots\\santa_nicolas_loop.workspot"
NICOLAS_WS_ANCHOR_DEPOT = "santa_v2077\\entities\\santa_ws_nicolas.ent"
NICOLAS_HIP_ANIMS = "base\\animations\\npc\\generic_characters\\male_fat\\interactive_scene\\generic_male_fat__stand__2h_on_hip__01.anims"

LIGHTS_DEPOT = "santa_v2077\\entities\\santa_holo_record_lights.ent"
TERMINAL_DEPOT = "santa_v2077\\entities\\santa_prop_terminal.ent"
TERMINAL_MESH = "base\\environment\\decoration\\electronics\\devices\\device_data_terminal\\device_data_terminal_a_entropy.mesh"

# Depot paths — Bárbara Cat (corporat_wa _mq026__woman_in_black + woman_average_sermo)
BARBARA_SRC_APP = "_mq026__woman_in_black"
BARBARA_RIG_DEPOT = "base\\characters\\head\\wa\\h0_029_wa_a__older\\h0_029_wa_a__older_skeleton.rig"
BARBARA_BODY_RIG = "base\\characters\\base_entities\\woman_base\\woman_base.rig"
BARBARA_AG_DEPOT = "santa_v2077\\animgraphs\\santa_barbara_sermo.animgraph"
BARBARA_LIP_DEPOT = "santa_v2077\\animations\\santa_barbara_lipsync.anims"
BARBARA_CSV_DEPOT = "santa_v2077\\animations\\santa_barbara_lipsync_db.csv"
BARBARA_APP_DEPOT = "santa_v2077\\characters\\santa_barbara.app"
BARBARA_ENT_DEPOT = "santa_v2077\\characters\\santa_barbara.ent"
BARBARA_WS_DEPOT = "santa_v2077\\workspots\\santa_barbara_loop.workspot"
BARBARA_WS_ANCHOR_DEPOT = "santa_v2077\\entities\\santa_ws_barbara.ent"
FEMALE_2H_ON_SIDES_A = "base\\animations\\npc\\generic_characters\\female_average\\interactive_scene\\generic_average_female_stand__2h_on_sides.anims"
FEMALE_2H_ON_SIDES_B = "base\\animations\\npc\\generic_characters\\female_average\\interactive_scene\\generic_average_female_stand_2h_on_sides.anims"

BARBARA_IDLE_CLIPS: list[tuple[int, str, float]] = [
    (4, "stand__2h_on_sides__01", 0.36),
    (5, "stand__2h_on_sides__01__shuffle__01", 0.18),
    (6, "stand__2h_on_sides__01__shuffle__02", 0.16),
    (7, "stand__2h_on_sides__01__deep_breath__01", 0.16),
    (8, "stand__2h_on_sides__01__rub_hands__01", 0.14),
]

BARBARA_GESTURE_CLIPS: list[tuple[int, str]] = [
    (21, "stand__2h_on_sides__01__talk__neutral__07"),
    (22, "stand__2h_on_sides__01__describe_down__01"),
    (23, "stand__2h_on_sides__01__no__head__01"),
    (24, "stand__2h_on_sides__01__yes__head__01"),
    (25, "stand__2h_on_sides__01__2h_flick__01"),
    (26, "stand__2h_on_sides__01__rh_flick__01"),
]

BARBARA_SPEECH_SPECS: list[tuple[int, str, str]] = [
    (1, "santa_025", "serious"),
    (2, "santa_026", "serious"),
    (3, "santa_030", "sarcastic"),
    (4, "santa_031", "concerned"),
    (5, "santa_033", "analytical"),
    (6, "santa_042", "sarcastic"),
    (7, "santa_053_barb_q1", "serious"),
    (8, "santa_054_barb_q2", "sarcastic"),
    (9, "santa_055_barb_go", "serious"),
]

# Clips verificados de Ricky (male_average)
RICKY_IDLE_CLIPS: list[tuple[int, str, float]] = [
    (4, "stand__2h_on_sides__01", 0.28),
    (5, "stand__2h_on_sides__01__shuffle__04", 0.12),
    (6, "stand__2h_on_sides__01__rub_hands__01", 0.11),
    (7, "stand__2h_on_sides__01__deep_breath__01", 0.11),
    (8, "stand__2h_on_sides__01__scratch_neck__01", 0.10),
    (9, "stand__2h_on_sides__01__stretch_neck__01", 0.10),
    (10, "stand__2h_on_sides__01__look_around__01", 0.09),
    (11, "stand__2h_on_sides__01__rub_hands__02", 0.09),
]

RICKY_GESTURE_CLIPS: list[tuple[int, str]] = [
    (21, "stand__2h_on_sides__01__talk__neutral__01"),
    (22, "stand__2h_on_sides__01__talk__neutral__02"),
    (23, "stand__2h_on_sides__01__talk__neutral__04"),
    (24, "stand__2h_on_sides__01__talk__neutral__07"),
    (25, "stand__2h_on_sides__01__2h_flick__01"),
    (26, "stand__2h_on_sides__01__rh_flick__01"),
    (27, "stand__2h_on_sides__01__describe_front__03"),
    (28, "stand__2h_on_sides__01__describe_left__01"),
    (29, "stand__2h_on_sides__01__describe_right__01"),
    (30, "stand__2h_on_sides__01__describe_down__01"),
    (31, "stand__2h_on_sides__01__this_or_that__01"),
    (32, "stand__2h_on_sides__01__yes__head__01"),
]

# Clips verificados de Nicolás Noel (male_fat 2h_on_hip)
NICOLAS_IDLE_CLIPS: list[tuple[int, str, float]] = [
    (4, "stand__2h_on_hip__01", 0.50),
    (5, "stand__2h_on_hip__01__shuffle__03", 0.25),
    (6, "stand__2h_on_hip__01__shift_right_center__01", 0.25),
]

NICOLAS_GESTURE_CLIPS: list[tuple[int, str]] = [
    (21, "stand__2h_on_hip__01__talk__neutral__01"),
    (22, "stand__2h_on_hip__01__talk__neutral__02"),
    (23, "stand__2h_on_hip__01__talk__neutral__03"),
    (24, "stand__2h_on_hip__01__talk__neutral__04"),
    (25, "stand__2h_on_hip__01__2h_flick__01"),
    (26, "stand__2h_on_hip__01__rh_flick__01"),
    (27, "stand__2h_on_hip__01__describe_front__01"),
    (28, "stand__2h_on_hip__01__describe_left__01"),
    (29, "stand__2h_on_hip__01__describe_right__01"),
    (30, "stand__2h_on_hip__01__shrug__01"),
    (31, "stand__2h_on_hip__01__calm_down__happy__01"),
    (32, "stand__2h_on_hip__01__whatever__happy__01"),
]

RICKY_SPEECH_SPECS: list[tuple[int, str, str]] = [
    (1, "santa_studio_ricky_01", "concerned"),
    (2, "santa_studio_ricky_02", "concerned"),
    (3, "santa_001", "concerned"),
    (4, "santa_002", "concerned"),
    (5, "santa_003", "sarcastic"),
    (6, "santa_004", "concerned"),
    (7, "santa_005", "analytical"),
    (8, "santa_006", "serious"),
    (9, "santa_007", "friendly"),
    (10, "santa_008", "sarcastic"),
    (11, "santa_037", "friendly"),
]

NICOLAS_SPEECH_SPECS: list[tuple[int, str, str]] = [
    (1, "santa_012", "friendly"),
    (2, "santa_013", "friendly"),
    (3, "santa_014", "concerned"),
    (4, "santa_015", "sarcastic"),
    (5, "santa_016", "friendly"),
    (6, "santa_017", "serious"),
    (7, "santa_018", "concerned"),
    (8, "santa_019", "sarcastic"),
    (9, "santa_020", "friendly"),
    (10, "santa_021", "serious"),
    (11, "santa_022", "concerned"),
    (12, "santa_023", "friendly"),
    (13, "santa_024", "concerned"),
]


def _find_ffmpeg() -> str:
    hit = shutil.which("ffmpeg")
    if hit:
        return hit
    fb = Path(r"C:\Users\educa\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe")
    if fb.is_file():
        return str(fb)
    raise RuntimeError("No se encontró ffmpeg.")


def _assert_no_ep1(text: str, label: str) -> None:
    if re.search(r'(?:^|["\\/])ep1[\\/]', text, re.I):
        raise RuntimeError(f"Referencia ep1 prohibida en {label}")


def _write_and_compile_cr2w(doc: dict[str, Any], json_path: Path, out_dir: Path, rt_dir: Path, expected_name: str) -> Path:
    txt = json.dumps(doc, indent=2, ensure_ascii=False)
    _assert_no_ep1(txt, expected_name)
    json_path.write_text(txt, encoding="utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    salgado_gen._run_wkit(["convert", "deserialize", str(json_path), "-o", str(out_dir)])
    bin_path = out_dir / expected_name
    if not bin_path.is_file() or bin_path.stat().st_size < 64:
        raise RuntimeError(f"Fallo al compilar CR2W: {bin_path}")
    salgado_gen._run_wkit(["convert", "serialize", str(bin_path), "-o", str(rt_dir)])
    rt_json = rt_dir / f"{expected_name}.json"
    if not rt_json.is_file():
        raise RuntimeError(f"Fallo round-trip serialize: {bin_path}")
    print(f"  [CR2W OK] {expected_name} ({bin_path.stat().st_size:,} B)")
    return bin_path


def _unbundle_man_fat_donors(tmp_dir: Path) -> dict[str, dict[str, Any]]:
    raw_dir = tmp_dir / "mf_raw"
    flat_dir = tmp_dir / "mf_flat"
    raw_dir.mkdir(parents=True, exist_ok=True)
    flat_dir.mkdir(parents=True, exist_ok=True)
    regex = r"(man_fat_sermo\.animgraph|h0_020_mf_c__middle_skeleton\.rig|generic_facial_additives\.anims|facial_reactions_male\.csv)$"
    for arc_name in (
        "basegame_4_appearance.archive",
        "basegame_4_gamedata.archive",
        "basegame_4_animation.archive",
        "memoryresident_1_general.archive",
    ):
        ap = CONTENT_DIR / arc_name
        if ap.is_file():
            subprocess.run([str(WK_CLI), "unbundle", str(ap), "-o", str(raw_dir), "-r", regex], capture_output=True, text=True, check=False)
    out: dict[str, dict[str, Any]] = {}
    for p in sorted(x for x in raw_dir.rglob("*") if x.is_file()):
        dst = flat_dir / p.name
        shutil.copy2(p, dst)
        res = subprocess.run([str(WK_CLI), "convert", "serialize", str(dst), "-o", str(flat_dir)], capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"Error serializando {p.name}: {res.stdout}\n{res.stderr}")
        out[p.name] = json.loads((flat_dir / f"{p.name}.json").read_text(encoding="utf-8"))
    for req in ("man_fat_sermo.animgraph", "h0_020_mf_c__middle_skeleton.rig", "generic_facial_additives.anims", "facial_reactions_male.csv"):
        if req not in out:
            raise FileNotFoundError(f"Falta donante man_fat requerido: {req}")
    return out


def _patch_santa_claus_app(santa_app_doc: dict[str, Any], sermo_depot: str, lip_depot: str) -> dict[str, Any]:
    """Parchea copia local de santa_claus.app (v0.9.13) sin tocar mods/dev_santa_cp2077."""
    doc = copy.deepcopy(santa_app_doc)
    doc["Header"]["ArchiveFileName"] = NICOLAS_APP_DEPOT
    rc = doc["Data"]["RootChunk"]
    ad = rc["appearances"][0]["Data"]

    def _patch_list(comps: list[Any], label: str) -> tuple[bool, bool]:
        got_face = False
        got_bank = False
        for c in comps:
            if not isinstance(c, dict):
                continue
            cname = c.get("name", {}).get("$value", "")
            if cname == "face_rig":
                c["graph"] = salgado_gen._str_resref(sermo_depot, flags="Obligatory")
                got_face = True
            elif cname == "man_face_base_animations":
                anims = c.get("animations", {})
                gp = anims.setdefault("gameplay", [])
                gp = [e for e in gp if e.get("animSet", {}).get("DepotPath", {}).get("$value") != lip_depot]
                gp.append({
                    "$type": "animAnimSetupEntry",
                    "animSet": salgado_gen._str_resref(lip_depot, flags="Default"),
                    "priority": 200,
                    "variableNames": [],
                })
                anims["gameplay"] = gp
                all_paths = [e.get("animSet", {}).get("DepotPath", {}).get("$value", "") for e in gp + anims.get("cinematics", [])]
                anims["hash"] = jali.fnv1a_64_str(all_paths)
                got_bank = True
        if not got_face or not got_bank:
            raise RuntimeError(f"Falta face_rig ({got_face}) o man_face_base_animations ({got_bank}) en {label}")
        return got_face, got_bank

    _patch_list(ad.get("components", []), "santa_claus.components")
    _patch_list(ad.get("compiledData", {}).get("Data", {}).get("Chunks", []), "santa_claus.Chunks")
    rdeps = ad.setdefault("resolvedDependencies", [])
    existing = {d.get("DepotPath", {}).get("$value") for d in rdeps if isinstance(d, dict)}
    for dp, fl in ((sermo_depot, "Obligatory"), (lip_depot, "Soft")):
        if dp not in existing:
            rdeps.append(salgado_gen._str_resref(dp, flags=fl))
    return doc


def _build_holo_lights_ent() -> dict[str, Any]:
    doc = salgado_gen._build_holo_record_lights_ent()
    doc["Header"]["ArchiveFileName"] = LIGHTS_DEPOT
    rc = doc["Data"]["RootChunk"]
    id_map = {
        "icarus_rec_key_light": ("889900000000000701", "santa_rec_key_light"),
        "icarus_rec_rim_light": ("889900000000000702", "santa_rec_rim_light"),
    }
    for comp in rc.get("components", []):
        cn = comp.get("name", {}).get("$value", "")
        if cn in id_map:
            comp["id"], comp["name"]["$value"] = id_map[cn]
    chunks = rc.get("compiledData", {}).get("Data", {}).get("Chunks", [])
    cruid_dict = rc.get("compiledData", {}).get("Data", {}).get("CruidDict", {})
    for idx, ch in enumerate(chunks):
        if isinstance(ch, dict):
            cn = ch.get("name", {}).get("$value", "")
            if cn in id_map:
                ch["id"], ch["name"]["$value"] = id_map[cn]
                cruid_dict[str(idx)] = id_map[cn][0]
    return doc


def _build_terminal_prop_ent(source_gen_doc: dict[str, Any]) -> dict[str, Any]:
    doc = copy.deepcopy(source_gen_doc)
    doc["Header"]["ArchiveFileName"] = TERMINAL_DEPOT
    rc = doc["Data"]["RootChunk"]

    def _tune(arr: list[Any]) -> None:
        for c in arr:
            if not isinstance(c, dict):
                continue
            cn = c.get("name", {}).get("$value", "")
            if cn == "componentON_0":
                c["isEnabled"] = 0
                if isinstance(c.get("mesh"), dict):
                    c["mesh"] = salgado_gen._str_resref(TERMINAL_MESH, flags="Embedded")
            elif cn == "stand_generator":
                c["isEnabled"] = 1
                if isinstance(c.get("mesh"), dict):
                    c["mesh"] = salgado_gen._str_resref(TERMINAL_MESH, flags="Embedded")
            elif c.get("$type") == "cpGameplayLightComponent":
                c["isEnabled"] = 0
            elif c.get("$type") == "gameLightComponent":
                c["isEnabled"] = 1
                c["color"] = {"$type": "Color", "Alpha": 255, "Blue": 255, "Green": 210, "Red": 40}
                c["intensity"] = 65
                c["radius"] = 2.2
                c["autoHideDistance"] = 60.0

    if isinstance(rc.get("components"), list):
        _tune(rc["components"])
    if isinstance(rc.get("compiledData"), dict):
        chunks = rc["compiledData"].get("Data", {}).get("Chunks")
        if isinstance(chunks, list):
            _tune(chunks)
    rc["resolvedDependencies"] = [salgado_gen._str_resref(TERMINAL_MESH, flags="Embedded")]
    return doc


def main() -> None:
    ffmpeg_bin = _find_ffmpeg()
    text_by_id = {str(r["id"]): str(r["es_sub"]) for r in SANTA_LINES}
    for d in (OUT_AG_DIR, OUT_ANIM_DIR, OUT_CHAR_DIR, OUT_ENT_DIR, OUT_WS_DIR, OUT_SANTA3D_CHAR_DIR):
        d.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="santa_actors_") as tmp:
        tmp_path = Path(tmp)
        wav_dir = tmp_path / "wavs"
        raw_dir = tmp_path / "raw"
        flat_dir = tmp_path / "flat"
        json_dir = tmp_path / "json"
        out_json = tmp_path / "out_json"
        rt_dir = tmp_path / "rt"
        for d in (wav_dir, raw_dir, flat_dir, json_dir, out_json, rt_dir):
            d.mkdir(parents=True, exist_ok=True)

        # ── 1. Ricky Goya JALI 30 FPS (man_average_sermo) ──
        print("[1/4] Generando JALI 30 FPS + Sermo AnimGraph para Ricky Goya...")
        ricky_donors = jali.unbundle_and_serialize_donors(
            wk_cli=WK_CLI,
            gender="man",
            rig_regex=r"h0_054_ma_b__middle_skeleton\.rig",
        )
        r_rig = ricky_donors["h0_054_ma_b__middle_skeleton.rig"]
        r_tracks = [t["$value"] for t in r_rig["Data"]["RootChunk"]["trackNames"]]
        r_joints = len(r_rig["Data"]["RootChunk"]["boneNames"])

        r_clips: list[dict[str, Any]] = []
        r_rows: list[tuple[int, int, str]] = []
        for clip_id, lid, emo in RICKY_SPEECH_SPECS:
            wav_p = wav_dir / f"{lid}.wav"
            idante._ogg_to_wav16k(ffmpeg_bin, AUDIO_ES_DIR / f"{lid}.ogg", wav_p)
            r_clips.append({"name": lid, "audio_path": wav_p, "text": text_by_id[lid], "lang": "es", "emotion": emo})
            r_rows.append((1, clip_id, lid))

        r_anims_json, r_stats = jali.build_lipsync_anims_json(
            template_anims_json=ricky_donors["generic_facial_additives.anims"],
            rig_depot_path=RICKY_RIG_DEPOT,
            rig_track_names=r_tracks,
            num_joints=r_joints,
            archive_depot_path=RICKY_LIP_DEPOT,
            clips=r_clips,
        )
        for st in r_stats:
            print(f"    [Ricky ] {st['name']:24s} dur={st['duration']:5.2f}s frames={st['frames']:3d} phonemes={st['phonemes']:3d}")
        r_csv_json = jali.build_lipsync_csv_json(ricky_donors["facial_reactions_male.csv"], RICKY_CSV_DEPOT, r_rows)
        r_ag_json = jali.build_live_sermo_animgraph_json(
            ricky_donors["man_average_sermo.animgraph"],
            RICKY_AG_DEPOT,
            RICKY_CSV_DEPOT,
            feature_name="SantaLipSync",
            feature_class="AnimFeature_SantaLipSync",
        )

        # ── 2. Nicolás Noel JALI 30 FPS (man_fat_sermo) ──
        print("[2/4] Generando JALI 30 FPS + man_fat_sermo AnimGraph para Nicolás Noel...")
        mf_donors = _unbundle_man_fat_donors(tmp_path)
        n_rig = mf_donors["h0_020_mf_c__middle_skeleton.rig"]
        n_tracks = [t["$value"] for t in n_rig["Data"]["RootChunk"]["trackNames"]]
        n_joints = len(n_rig["Data"]["RootChunk"]["boneNames"])

        n_clips: list[dict[str, Any]] = []
        n_rows: list[tuple[int, int, str]] = []
        for clip_id, lid, emo in NICOLAS_SPEECH_SPECS:
            wav_p = wav_dir / f"{lid}.wav"
            idante._ogg_to_wav16k(ffmpeg_bin, AUDIO_ES_DIR / f"{lid}.ogg", wav_p)
            n_clips.append({"name": lid, "audio_path": wav_p, "text": text_by_id[lid], "lang": "es", "emotion": emo})
            n_rows.append((1, clip_id, lid))

        n_anims_json, n_stats = jali.build_lipsync_anims_json(
            template_anims_json=mf_donors["generic_facial_additives.anims"],
            rig_depot_path=NICOLAS_RIG_DEPOT,
            rig_track_names=n_tracks,
            num_joints=n_joints,
            archive_depot_path=NICOLAS_LIP_DEPOT,
            clips=n_clips,
        )
        for st in n_stats:
            print(f"    [Nicolas] {st['name']:23s} dur={st['duration']:5.2f}s frames={st['frames']:3d} phonemes={st['phonemes']:3d}")
        n_csv_json = jali.build_lipsync_csv_json(mf_donors["facial_reactions_male.csv"], NICOLAS_CSV_DEPOT, n_rows)
        n_ag_json = jali.build_live_sermo_animgraph_json(
            mf_donors["man_fat_sermo.animgraph"],
            NICOLAS_AG_DEPOT,
            NICOLAS_CSV_DEPOT,
            feature_name="SantaLipSync",
            feature_class="AnimFeature_SantaLipSync",
        )

        # ── 2b. Bárbara Cat JALI 30 FPS (woman_average_sermo) ──
        print("[2b/4] Generando JALI 30 FPS + woman_average_sermo AnimGraph para Bárbara Cat...")
        wa_donors = jali.unbundle_and_serialize_donors(
            wk_cli=WK_CLI,
            gender="woman",
            rig_regex=r"h0_0(?:29_wa_a__older|01_wa_c__misty)_skeleton\.rig",
        )
        b_rig_key = "h0_029_wa_a__older_skeleton.rig" if "h0_029_wa_a__older_skeleton.rig" in wa_donors else "h0_001_wa_c__misty_skeleton.rig"
        b_rig_depot = BARBARA_RIG_DEPOT if b_rig_key == "h0_029_wa_a__older_skeleton.rig" else "base\\characters\\head\\wa\\h0_001_wa_c__misty\\h0_001_wa_c__misty_skeleton.rig"
        b_rig = wa_donors[b_rig_key]
        b_tracks = [t["$value"] for t in b_rig["Data"]["RootChunk"]["trackNames"]]
        b_joints = len(b_rig["Data"]["RootChunk"]["boneNames"])

        b_clips: list[dict[str, Any]] = []
        b_rows: list[tuple[int, int, str]] = []
        for clip_id, lid, emo in BARBARA_SPEECH_SPECS:
            wav_p = wav_dir / f"{lid}.wav"
            idante._ogg_to_wav16k(ffmpeg_bin, AUDIO_ES_DIR / f"{lid}.ogg", wav_p)
            b_clips.append({"name": lid, "audio_path": wav_p, "text": text_by_id[lid], "lang": "es", "emotion": emo})
            b_rows.append((1, clip_id, lid))

        b_anims_json, b_stats = jali.build_lipsync_anims_json(
            template_anims_json=wa_donors["generic_facial_additives.anims"],
            rig_depot_path=b_rig_depot,
            rig_track_names=b_tracks,
            num_joints=b_joints,
            archive_depot_path=BARBARA_LIP_DEPOT,
            clips=b_clips,
        )
        for st in b_stats:
            print(f"    [Barbara] {st['name']:23s} dur={st['duration']:5.2f}s frames={st['frames']:3d} phonemes={st['phonemes']:3d}")
        b_csv_json = jali.build_lipsync_csv_json(wa_donors["facial_reactions_male.csv"], BARBARA_CSV_DEPOT, b_rows)
        b_ag_json = jali.build_live_sermo_animgraph_json(
            wa_donors["woman_average_sermo.animgraph"],
            BARBARA_AG_DEPOT,
            BARBARA_CSV_DEPOT,
            feature_name="SantaLipSync",
            feature_class="AnimFeature_SantaLipSync",
        )

        # ── 3. Donantes de cuerpos, workspots y props ──
        print("[3/4] Extrayendo donantes (.app/.ent, workspots, animsets, power_generator)...")
        salgado_gen._run_wkit([
            "unbundle", str(APP_ARC), "-o", str(raw_dir), "-r",
            r"(appearances\\citizen\\citizen__corporat_(ma|wa)\.app|entities\\citizen\\citizen__corporat_(ma|wa)\.ent)$",
        ])
        salgado_gen._run_wkit([
            "unbundle", str(GAMEDATA_ARC), "-o", str(raw_dir), "-r",
            r"(q001_ripperdoc_chair\.ent|workspots_shutters\.ent|power_generator\.ent)$",
        ])
        salgado_gen._run_wkit([
            "unbundle", str(MEM_RES_ARC), "-o", str(raw_dir), "-r",
            r"generic__stand_ground__stand_around__08\.workspot$",
        ])
        salgado_gen._run_wkit([
            "unbundle", str(ANIM_ARC), "-o", str(raw_dir), "-r",
            r"(generic_male_average__stand__2h_on_sides__01|generic_male_fat__stand__2h_on_hip__01|generic_average_female_stand_{1,2}2h_on_sides)\.anims$",
        ])
        for rf in sorted(p for p in raw_dir.rglob("*") if p.is_file()):
            sf = flat_dir / rf.name
            shutil.copy2(rf, sf)
            salgado_gen._run_wkit(["convert", "serialize", str(sf), "-o", str(json_dir)])

        # Serializar copia de santa_claus.app (v0.9.13)
        santa_app_copy = flat_dir / "santa_claus.app"
        shutil.copy2(SRC_SANTA_APP, santa_app_copy)
        salgado_gen._run_wkit(["convert", "serialize", str(santa_app_copy), "-o", str(json_dir)])

        def lj(name: str) -> dict[str, Any]:
            p = json_dir / f"{name}.json"
            if not p.is_file():
                raise FileNotFoundError(f"Falta JSON serializado: {p}")
            return json.loads(p.read_text(encoding="utf-8"))

        ma_clips = {e["Data"]["animation"]["Data"]["name"]["$value"] for e in lj("generic_male_average__stand__2h_on_sides__01.anims")["Data"]["RootChunk"]["animations"]}
        mf_clips = {e["Data"]["animation"]["Data"]["name"]["$value"] for e in lj("generic_male_fat__stand__2h_on_hip__01.anims")["Data"]["RootChunk"]["animations"]}
        wa_clips: set[str] = set()
        for anim_name in (
            "generic_average_female_stand__2h_on_sides.anims",
            "generic_average_female_stand_2h_on_sides.anims",
        ):
            for e in lj(anim_name)["Data"]["RootChunk"]["animations"]:
                wa_clips.add(e["Data"]["animation"]["Data"]["name"]["$value"])

        # Ricky Goya CR2Ws
        r_app_doc = salgado_gen._build_sermo_npc_app(
            lj("citizen__corporat_ma.app"), RICKY_SRC_APP, RICKY_APP_DEPOT, RICKY_AG_DEPOT, RICKY_LIP_DEPOT, mesh_app_overrides={}
        )
        r_ent_doc = salgado_gen._build_sermo_npc_ent(lj("citizen__corporat_ma.ent"), RICKY_ENT_DEPOT, RICKY_APP_DEPOT)
        r_ws_doc = salgado_gen._build_conversational_workspot(
            lj("generic__stand_ground__stand_around__08.workspot"),
            archive_depot_path=RICKY_WS_DEPOT,
            rig_depot=salgado_gen.MAN_BASE_RIG,
            animset_depots=[RICKY_SIDES_ANIMS],
            idle_anim_name="stand__2h_on_sides__01",
            idle_clips_spec=RICKY_IDLE_CLIPS,
            gesture_clips_spec=RICKY_GESTURE_CLIPS,
            valid_clip_names=ma_clips,
        )
        r_anchor_doc = salgado_gen._build_workspot_anchor_ent(
            lj("q001_ripperdoc_chair.ent"), lj("workspots_shutters.ent"), RICKY_WS_ANCHOR_DEPOT, RICKY_WS_DEPOT, "889900000000000101"
        )

        # Nicolás Noel CR2Ws
        n_app_doc = _patch_santa_claus_app(lj("santa_claus.app"), NICOLAS_AG_DEPOT, NICOLAS_LIP_DEPOT)
        n_ws_doc = salgado_gen._build_conversational_workspot(
            lj("generic__stand_ground__stand_around__08.workspot"),
            archive_depot_path=NICOLAS_WS_DEPOT,
            rig_depot=NICOLAS_BODY_RIG,
            animset_depots=[NICOLAS_HIP_ANIMS],
            idle_anim_name="stand__2h_on_hip__01",
            idle_clips_spec=NICOLAS_IDLE_CLIPS,
            gesture_clips_spec=NICOLAS_GESTURE_CLIPS,
            valid_clip_names=mf_clips,
        )
        n_anchor_doc = salgado_gen._build_workspot_anchor_ent(
            lj("q001_ripperdoc_chair.ent"), lj("workspots_shutters.ent"), NICOLAS_WS_ANCHOR_DEPOT, NICOLAS_WS_DEPOT, "889900000000000102"
        )

        # Bárbara Cat CR2Ws
        b_app_doc = salgado_gen._build_sermo_npc_app(
            lj("citizen__corporat_wa.app"), BARBARA_SRC_APP, BARBARA_APP_DEPOT, BARBARA_AG_DEPOT, BARBARA_LIP_DEPOT, mesh_app_overrides={}
        )
        b_ent_doc = salgado_gen._build_sermo_npc_ent(lj("citizen__corporat_wa.ent"), BARBARA_ENT_DEPOT, BARBARA_APP_DEPOT)
        b_ws_doc = salgado_gen._build_conversational_workspot(
            lj("generic__stand_ground__stand_around__08.workspot"),
            archive_depot_path=BARBARA_WS_DEPOT,
            rig_depot=BARBARA_BODY_RIG,
            animset_depots=[FEMALE_2H_ON_SIDES_A, FEMALE_2H_ON_SIDES_B],
            idle_anim_name="stand__2h_on_sides__01",
            idle_clips_spec=BARBARA_IDLE_CLIPS,
            gesture_clips_spec=BARBARA_GESTURE_CLIPS,
            valid_clip_names=wa_clips,
        )
        b_anchor_doc = salgado_gen._build_workspot_anchor_ent(
            lj("q001_ripperdoc_chair.ent"), lj("workspots_shutters.ent"), BARBARA_WS_ANCHOR_DEPOT, BARBARA_WS_DEPOT, "889900000000000103"
        )

        lights_doc = _build_holo_lights_ent()
        term_doc = _build_terminal_prop_ent(lj("power_generator.ent"))

        # ── 4. Compilar todos los CR2W con verificación round-trip ──
        print("[4/4] Compilando y verificando round-trip de todos los CR2W...")
        outputs = [
            (r_ag_json, OUT_AG_DIR, "santa_ricky_sermo.animgraph"),
            (r_anims_json, OUT_ANIM_DIR, "santa_ricky_lipsync.anims"),
            (r_csv_json, OUT_ANIM_DIR, "santa_ricky_lipsync_db.csv"),
            (r_app_doc, OUT_CHAR_DIR, "santa_ricky.app"),
            (r_ent_doc, OUT_CHAR_DIR, "santa_ricky.ent"),
            (r_ws_doc, OUT_WS_DIR, "santa_ricky_loop.workspot"),
            (r_anchor_doc, OUT_ENT_DIR, "santa_ws_ricky.ent"),
            (n_ag_json, OUT_AG_DIR, "santa_nicolas_sermo.animgraph"),
            (n_anims_json, OUT_ANIM_DIR, "santa_nicolas_lipsync.anims"),
            (n_csv_json, OUT_ANIM_DIR, "santa_nicolas_lipsync_db.csv"),
            (n_app_doc, OUT_SANTA3D_CHAR_DIR, "santa_claus.app"),
            (n_ws_doc, OUT_WS_DIR, "santa_nicolas_loop.workspot"),
            (n_anchor_doc, OUT_ENT_DIR, "santa_ws_nicolas.ent"),
            (b_ag_json, OUT_AG_DIR, "santa_barbara_sermo.animgraph"),
            (b_anims_json, OUT_ANIM_DIR, "santa_barbara_lipsync.anims"),
            (b_csv_json, OUT_ANIM_DIR, "santa_barbara_lipsync_db.csv"),
            (b_app_doc, OUT_CHAR_DIR, "santa_barbara.app"),
            (b_ent_doc, OUT_CHAR_DIR, "santa_barbara.ent"),
            (b_ws_doc, OUT_WS_DIR, "santa_barbara_loop.workspot"),
            (b_anchor_doc, OUT_ENT_DIR, "santa_ws_barbara.ent"),
            (lights_doc, OUT_ENT_DIR, "santa_holo_record_lights.ent"),
            (term_doc, OUT_ENT_DIR, "santa_prop_terminal.ent"),
        ]
        for doc, odir, fname in outputs:
            _write_and_compile_cr2w(doc, out_json / f"{fname}.json", odir, rt_dir, fname)

    print(f"\n[DONE] {len(outputs)} CR2W compilados y verificados en {ARCH_ROOT}")


if __name__ == "__main__":
    main()
