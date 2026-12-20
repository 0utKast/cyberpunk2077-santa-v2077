# -*- coding: utf-8 -*-
"""
build_santa_holiday_weapons.py — S.A.N.T.A. v2.077 v1.1.0 Holiday Arsenal Generator.

Synthesizes 100% Base-Game (0 ep1, 100% Open Permissions) custom CR2W assets for:
  1. "Candy Cane" SMG (`Items.SantaV2077_CandyCaneSMG`, Militech Saratoga chassis)
     Finish: Crimson Red + Snow White alternating diagonal stripe microblend + Festive Gold trim + Candy-Red emissive sights
  2. "Tannenbaum-2077" LMG (`Items.SantaV2077_TreeLMG`, Constitutional Arms M2067 Defender chassis)
     Finish: Deep Metallic Pine Green + Gold & Crimson holiday ornament accents + Festive Green/Gold emissive details
  3. "Tactical Coal" Pistol (`Items.SantaV2077_TacticalCoal`, Constitutional Arms Unity chassis)
     Finish: Matte Charcoal Carbon Fiber + Glowing Ember Red accents & fiery emissive sights
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = MOD_ROOT.parents[1]
WK_CLI = WORKSPACE_ROOT / "tools" / "sdk" / "wolvenkit_cli" / "WolvenKit.CLI.exe"
CP_CONTENT_DIR = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content")
CACHE_DIR = MOD_ROOT / "tmp_json" / "weapons_cache"
RAW_DIR = CACHE_DIR / "_raw"

CARBON_TPL = "base\\surfaces\\materials\\fabric\\carbon_fiber\\carbon_fiber_01_30.mltemplate"
METAL_TPL = "base\\surfaces\\materials\\metal\\metal_generic_hq\\metal_generic_hq_01_30.mltemplate"
PLASTIC_TPL = "base\\surfaces\\materials\\plastic\\plastic_hq\\plastic_tech_hq_01_30.mltemplate"
STRIPE_MICROBLEND = "base\\surfaces\\microblends\\stripes_hazard_a.xbm"

OUT_BASE = MOD_ROOT / "wolvenkit_src" / "archive" / "santa_v2077" / "weapons"
FACTORY_JSON = MOD_ROOT / "wolvenkit_src" / "archive" / "santa_v2077" / "factories" / "santa_items.csv.json"


def cname(val: str) -> dict[str, Any]:
    return {"$type": "CName", "$storage": "string", "$value": val}


def resref(path: str, flags: str = "Default") -> dict[str, Any]:
    return {"DepotPath": {"$type": "ResourcePath", "$storage": "string", "$value": path}, "Flags": flags}


def assert_no_ep1(text: str, label: str) -> None:
    if re.search(r'(?:^|["\\/])ep1[\\/]', text, re.I):
        raise RuntimeError(f"EP1 reference forbidden in {label}")


def ensure_assets(rels: list[str]) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    missing = [r for r in rels if not (RAW_DIR / r).is_file()]
    if missing:
        for arch in sorted(CP_CONTENT_DIR.glob("basegame_*.archive")):
            still = [r for r in missing if not (RAW_DIR / r).is_file()]
            if not still:
                break
            regex = "^(" + "|".join(r.replace("\\", r"[\\/]") for r in still) + ")$"
            subprocess.run([str(WK_CLI), "unbundle", str(arch), "-o", str(RAW_DIR), "-r", regex, "-v", "Minimal"], capture_output=True)
        missing = [r for r in rels if not (RAW_DIR / r).is_file()]
        if missing:
            raise FileNotFoundError(f"Missing base-game assets: {missing}")

    to_ser = [RAW_DIR / r for r in rels if not (CACHE_DIR / f"{Path(r).name}.json").is_file()]
    if to_ser:
        subprocess.run([str(WK_CLI), "convert", "serialize", *[str(p) for p in to_ser], "-o", str(CACHE_DIR)], check=True, capture_output=True)


def pick_holiday_palette(mlt_json: Path) -> dict[str, str]:
    cols = json.loads(mlt_json.read_text(encoding="utf-8"))["Data"]["RootChunk"].get("overrides", {}).get("colorScale", [])
    reds, whites, pines, golds, blacks, embers = [], [], [], [], [], []
    for c in cols:
        nm = c["n"]["$value"]
        if nm.startswith("null_"):
            continue
        r, g, b = [float(x) for x in c["v"]["Elements"]]
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        mx, mn = max(r, g, b), min(r, g, b)
        sat = (mx - mn) / max(mx, 1e-6)
        if r > 0.45 and r > g * 2.2 and r > b * 2.2:
            reds.append((r - max(g, b), nm))
        if lum > 0.70 and sat < 0.08:
            whites.append((lum, nm))
        # Deep rich Christmas pine green (avoid neon lime!)
        if 0.02 <= r <= 0.16 and 0.14 <= g <= 0.45 and 0.03 <= b <= 0.20 and g > r * 1.6 and g > b * 1.25:
            pines.append((g - (r + b) * 0.6, nm))
        if r > 0.55 and g > 0.38 and b < 0.20 and r >= g:
            golds.append((r + g - b * 2.0, nm))
        if 0.01 <= lum <= 0.05 and sat < 0.25:
            blacks.append((lum, nm))
        if r > 0.50 and 0.10 <= g <= 0.28 and b < 0.08:
            embers.append((r - b, nm))
    return {
        "red": max(reds)[1],
        "white": max(whites)[1],
        "pine": max(pines)[1] if pines else "07c352_null",
        "gold": max(golds)[1],
        "black": min(blacks)[1],
        "ember": max(embers)[1] if embers else max(reds)[1],
    }


def build_mlsetup(src_json: Path, archive_rel: str, rule_fn) -> dict[str, Any]:
    doc = json.loads(src_json.read_text(encoding="utf-8"))
    doc["Header"]["ArchiveFileName"] = archive_rel
    layers = doc["Data"]["RootChunk"].get("layers", [])
    for idx, ly in enumerate(layers):
        mat_path = ly.get("material", {}).get("DepotPath", {}).get("$value", "")
        cur_op = float(ly.get("opacity", 1.0))
        if mat_path.lower().endswith("unused.mltemplate") or cur_op <= 0.001:
            continue
        spec = rule_fn(idx, ly)
        if not spec:
            continue
        if "template" in spec:
            ly["material"] = resref(spec["template"])
        if "color" in spec:
            ly["colorScale"] = cname(spec["color"])
        if "mat_tile" in spec:
            ly["matTile"] = float(spec["mat_tile"])
        if "microblend" in spec:
            ly["microblend"] = resref(spec["microblend"])
            ly["mbTile"] = float(spec.get("mb_tile", 4.0))
            ly["microblendContrast"] = float(spec.get("mb_contrast", 0.92))
            ly["microblendNormalStrength"] = 0.0
        if spec.get("reset_levels", False):
            ly["metalLevelsIn"] = cname("null")
            ly["metalLevelsOut"] = cname("null")
            ly["roughLevelsIn"] = cname("null")
            ly["roughLevelsOut"] = cname("null")
            ly["normalStrength"] = cname("null")
        if "opacity" in spec:
            ly["opacity"] = float(spec["opacity"])
    return doc


def _iter_mesh_mats(rc: dict[str, Any]):
    lmb = rc.get("localMaterialBuffer") or {}
    for m in lmb.get("materials") or []:
        yield m
    for m in (lmb.get("rawData") or {}).get("Data", {}).get("Files") or []:
        yield m
    for m in rc.get("preloadLocalMaterialInstances") or []:
        yield m


def build_mesh(
    src_mesh_json: Path,
    archive_rel: str,
    new_mlsetup: str,
    *,
    emissive_rgb: tuple[int, int, int] | None = None,
    emissive_ev: float = 10.0,
) -> dict[str, Any]:
    doc = json.loads(src_mesh_json.read_text(encoding="utf-8"))
    doc["Header"]["ArchiveFileName"] = archive_rel
    rc = doc["Data"]["RootChunk"]
    for mat in _iter_mesh_mats(rc):
        md = mat.get("RootChunk") or mat.get("Data") or mat
        for v in md.get("values", []):
            if not isinstance(v, dict):
                continue
            if "MultilayerSetup" in v:
                v["MultilayerSetup"] = resref(new_mlsetup)
            for val in v.values():
                if isinstance(val, dict) and "DepotPath" in val:
                    dp = val["DepotPath"].get("$value", "")
                    if isinstance(dp, str) and dp.lower().startswith("ep1\\"):
                        val["DepotPath"]["$value"] = "base\\" + dp[4:]
            if emissive_rgb and "EmissiveColor" in v:
                ec = v["EmissiveColor"]
                ec["Red"], ec["Green"], ec["Blue"], ec["Alpha"] = emissive_rgb[0], emissive_rgb[1], emissive_rgb[2], 255
            if emissive_rgb and "EmissiveEV" in v:
                v["EmissiveEV"] = emissive_ev
    # Keep single clean appearance list without EP1 overrides
    ep1_apps = {"krausser", "nusa", "amazon", "reed", "kurt", "angelica"}
    rc["appearances"] = [
        a for a in (rc.get("appearances") or [])
        if a.get("Data", {}).get("name", {}).get("$value") not in ep1_apps
    ]
    return doc


def build_default_app(src_app_json: Path, archive_rel: str, mesh_swaps: dict[str, str]) -> dict[str, Any]:
    doc = json.loads(src_app_json.read_text(encoding="utf-8"))
    doc["Header"]["ArchiveFileName"] = archive_rel
    rc = doc["Data"]["RootChunk"]
    apps = rc.get("appearances") or []
    chosen = next((a for a in apps if a.get("Data", {}).get("name", {}).get("$value") == "default"), None)
    if chosen is None and apps:
        chosen = apps[0]
    chosen = copy.deepcopy(chosen)
    ad = chosen["Data"]
    ad["name"] = cname("default")
    for comp in (ad.get("components") or []):
        if not isinstance(comp, dict):
            continue
        m = comp.get("mesh")
        if isinstance(m, dict) and "DepotPath" in m:
            cur = m["DepotPath"].get("$value", "")
            for suffix, new_dep in mesh_swaps.items():
                if cur.lower().endswith(suffix.lower()):
                    m["DepotPath"]["$value"] = new_dep
                    comp["meshAppearance"] = cname("default")
                    break
    rc["appearances"] = [chosen]
    rc["commonCookData"] = None
    return doc


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(data, indent=2, ensure_ascii=False)
    assert_no_ep1(txt, str(path))
    path.write_text(txt, encoding="utf-8")


def main() -> int:
    unity_ml = r"base\weapons\firearms\handgun\constitutional_liberty\entities\meshes\textures\ml_w_handgun__constitutional_liberty__base1_01_default_unity.mlsetup"
    sara_body_ml = r"base\weapons\firearms\smg\militech_saratoga\entities\meshes\textures\ml_w_smg__militech_saratoga__base1_01_default.mlsetup"
    sara_stock_ml = r"base\weapons\firearms\smg\militech_saratoga\entities\meshes\textures\ml_w_smg__militech_saratoga__rcv1_01_stock_01_default.mlsetup"
    sara_mag_ml = r"base\weapons\firearms\smg\militech_saratoga\entities\meshes\textures\ml_w_smg__militech_saratoga__mag_std_01_default.mlsetup"
    def_b1_ml = r"base\weapons\firearms\lmg\constitutional_defender\entities\meshes\textures\ml_w_lmg__constitutional_defender__base1_01_military1.mlsetup"
    def_b2_ml = r"base\weapons\firearms\lmg\constitutional_defender\entities\meshes\textures\ml_w_lmg__constitutional_defender__base1_02_military1.mlsetup"
    def_rcv_ml = r"base\weapons\firearms\lmg\constitutional_defender\entities\meshes\textures\ml_w_lmg__constitutional_defender__rcv1_01_military1.mlsetup"
    def_mag_ml = r"base\weapons\firearms\lmg\constitutional_defender\entities\meshes\textures\ml_w_lmg__constitutional_defender__mag_stdr_01_military1.mlsetup"

    print("[1/4] Ensuring base-game Unity MLSetup & templates...")
    ensure_assets([unity_ml, sara_body_ml, sara_stock_ml, sara_mag_ml, def_b1_ml, def_b2_ml, def_rcv_ml, def_mag_ml])

    pal = pick_holiday_palette(CACHE_DIR / "metal_generic_hq_01_30.mltemplate.json")
    print("      Holiday Palette:", pal)

    # ------------------------------------------------------------------
    # 1. CANDY CANE SMG (Militech Saratoga) — Crimson & Snow White Stripes + Gold
    # ------------------------------------------------------------------
    cc_pref = "santa_v2077\\weapons\\candycane"
    cc_dir = OUT_BASE / "candycane"

    def cc_rule(idx: int, ly: dict[str, Any]) -> dict[str, Any]:
        cur_op = float(ly.get("opacity", 1.0))
        if idx == 0:
            return {"template": PLASTIC_TPL, "color": pal["white"], "opacity": 1.0, "reset_levels": True}
        if idx in (2, 5, 15, 18):
            return {
                "template": PLASTIC_TPL, "color": pal["red"], "opacity": 1.0,
                "microblend": STRIPE_MICROBLEND, "mb_tile": 4.0, "mb_contrast": 0.96,
                "reset_levels": True,
            }
        if idx in (3, 4):
            return {"template": METAL_TPL, "color": pal["gold"], "opacity": 1.0, "reset_levels": True}
        cycle = (pal["red"], pal["white"], pal["gold"])
        col = cycle[idx % 3]
        tpl = METAL_TPL if col == pal["gold"] else PLASTIC_TPL
        return {"template": tpl, "color": col, "opacity": cur_op, "reset_levels": True}

    save_json(cc_dir / "candycane_body.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(sara_body_ml).name}.json", f"{cc_pref}\\candycane_body.mlsetup", cc_rule))
    save_json(cc_dir / "candycane_stock.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(sara_stock_ml).name}.json", f"{cc_pref}\\candycane_stock.mlsetup", cc_rule))
    save_json(cc_dir / "candycane_mag.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(sara_mag_ml).name}.json", f"{cc_pref}\\candycane_mag.mlsetup", cc_rule))

    save_json(cc_dir / "candycane_body.mesh.json", build_mesh(CACHE_DIR / "w_smg__militech_saratoga__base1_01.mesh.json", f"{cc_pref}\\candycane_body.mesh", f"{cc_pref}\\candycane_body.mlsetup", emissive_rgb=(255, 35, 65), emissive_ev=11.0))
    save_json(cc_dir / "candycane_stock.mesh.json", build_mesh(CACHE_DIR / "w_smg__militech_saratoga__base1_01_stock_01.mesh.json", f"{cc_pref}\\candycane_stock.mesh", f"{cc_pref}\\candycane_stock.mlsetup"))
    save_json(cc_dir / "candycane_mag.mesh.json", build_mesh(CACHE_DIR / "w_smg__militech_saratoga__mag_std_01.mesh.json", f"{cc_pref}\\candycane_mag.mesh", f"{cc_pref}\\candycane_mag.mlsetup"))
    save_json(cc_dir / "candycane_mag_empty.mesh.json", build_mesh(CACHE_DIR / "w_smg__militech_saratoga__mag_stdr_01.mesh.json", f"{cc_pref}\\candycane_mag_empty.mesh", f"{cc_pref}\\candycane_mag.mlsetup"))

    cc_swaps = {
        "w_smg__militech_saratoga__base1_01.mesh": f"{cc_pref}\\candycane_body.mesh",
        "w_smg__militech_saratoga__base1_01_stock_01.mesh": f"{cc_pref}\\candycane_stock.mesh",
        "w_smg__militech_saratoga__mag_std_01.mesh": f"{cc_pref}\\candycane_mag.mesh",
        "w_smg__militech_saratoga__mag_stdr_01.mesh": f"{cc_pref}\\candycane_mag_empty.mesh",
    }
    save_json(cc_dir / "candycane.app.json", build_default_app(CACHE_DIR / "w_smg__militech_saratoga.app.json", f"{cc_pref}\\candycane.app", cc_swaps))
    save_json(cc_dir / "candycane_base1.app.json", build_default_app(CACHE_DIR / "w_submachinegun__militech_saratoga__base1_01.app.json", f"{cc_pref}\\candycane_base1.app", cc_swaps))
    save_json(cc_dir / "candycane_mag.app.json", build_default_app(CACHE_DIR / "w_submachinegun__militech_saratoga__mag_std_01.app.json", f"{cc_pref}\\candycane_mag.app", cc_swaps))
    save_json(cc_dir / "candycane_mag_empty.app.json", build_default_app(CACHE_DIR / "w_submachinegun__militech_saratoga__mag_stdr_01.app.json", f"{cc_pref}\\candycane_mag_empty.app", cc_swaps))

    # ------------------------------------------------------------------
    # 2. TANNENBAUM-2077 LMG (Constitutional Defender) — Pine Green + Gold & Red Ornaments
    # ------------------------------------------------------------------
    tr_pref = "santa_v2077\\weapons\\tannenbaum"
    tr_dir = OUT_BASE / "tannenbaum"

    def tr_rule(idx: int, ly: dict[str, Any]) -> dict[str, Any]:
        cur_op = float(ly.get("opacity", 1.0))
        keep_op = cur_op if cur_op < 0.5 else 1.0
        if idx in (0, 1, 2, 5, 6, 9, 10, 12, 15, 16):
            return {"template": METAL_TPL, "color": pal["pine"], "opacity": keep_op, "reset_levels": True}
        if idx in (3, 4, 11, 14):
            return {"template": PLASTIC_TPL, "color": pal["red"], "opacity": keep_op, "reset_levels": True}
        return {"template": METAL_TPL, "color": pal["gold"], "opacity": keep_op, "reset_levels": True}

    save_json(tr_dir / "tannenbaum_b1.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(def_b1_ml).name}.json", f"{tr_pref}\\tannenbaum_b1.mlsetup", tr_rule))
    save_json(tr_dir / "tannenbaum_b2.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(def_b2_ml).name}.json", f"{tr_pref}\\tannenbaum_b2.mlsetup", tr_rule))
    save_json(tr_dir / "tannenbaum_rcv.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(def_rcv_ml).name}.json", f"{tr_pref}\\tannenbaum_rcv.mlsetup", tr_rule))
    save_json(tr_dir / "tannenbaum_mag.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(def_mag_ml).name}.json", f"{tr_pref}\\tannenbaum_mag.mlsetup", tr_rule))

    save_json(tr_dir / "tannenbaum_b1.mesh.json", build_mesh(CACHE_DIR / "w_lmg__constitutional_defender__base1_01.mesh.json", f"{tr_pref}\\tannenbaum_b1.mesh", f"{tr_pref}\\tannenbaum_b1.mlsetup", emissive_rgb=(60, 255, 110), emissive_ev=11.0))
    save_json(tr_dir / "tannenbaum_b2.mesh.json", build_mesh(CACHE_DIR / "w_lmg__constitutional_defender__base1_02.mesh.json", f"{tr_pref}\\tannenbaum_b2.mesh", f"{tr_pref}\\tannenbaum_b2.mlsetup", emissive_rgb=(255, 210, 40), emissive_ev=10.0))
    save_json(tr_dir / "tannenbaum_rcv.mesh.json", build_mesh(CACHE_DIR / "w_lmg__constitutional_defender__rcv1_01.mesh.json", f"{tr_pref}\\tannenbaum_rcv.mesh", f"{tr_pref}\\tannenbaum_rcv.mlsetup"))
    save_json(tr_dir / "tannenbaum_mag_empty.mesh.json", build_mesh(CACHE_DIR / "w_lmg__constitutional_defender__mag_stdr_01.mesh.json", f"{tr_pref}\\tannenbaum_mag_empty.mesh", f"{tr_pref}\\tannenbaum_mag.mlsetup"))

    tr_swaps = {
        "w_lmg__constitutional_defender__base1_01.mesh": f"{tr_pref}\\tannenbaum_b1.mesh",
        "w_lmg__constitutional_defender__base1_02.mesh": f"{tr_pref}\\tannenbaum_b2.mesh",
        "w_lmg__constitutional_defender__rcv1_01.mesh": f"{tr_pref}\\tannenbaum_rcv.mesh",
        "w_lmg__constitutional_defender__mag_stdr_01.mesh": f"{tr_pref}\\tannenbaum_mag_empty.mesh",
    }
    save_json(tr_dir / "tannenbaum.app.json", build_default_app(CACHE_DIR / "w_lmg__constitutional_defender.app.json", f"{tr_pref}\\tannenbaum.app", tr_swaps))
    save_json(tr_dir / "tannenbaum_base1.app.json", build_default_app(CACHE_DIR / "w_lmg__constitutional_defender__base1_01.app.json", f"{tr_pref}\\tannenbaum_base1.app", tr_swaps))
    save_json(tr_dir / "tannenbaum_rcv1.app.json", build_default_app(CACHE_DIR / "w_lmg__constitutional_defender__rcv1_01.app.json", f"{tr_pref}\\tannenbaum_rcv1.app", tr_swaps))
    save_json(tr_dir / "tannenbaum_mag_empty.app.json", build_default_app(CACHE_DIR / "w_lmg__constitutional_defender__mag_stdr_01.app.json", f"{tr_pref}\\tannenbaum_mag_empty.app", tr_swaps))

    # ------------------------------------------------------------------
    # 3. TACTICAL COAL PISTOL (Constitutional Unity) — Matte Coal + Glowing Ember Red
    # ------------------------------------------------------------------
    co_pref = "santa_v2077\\weapons\\coal"
    co_dir = OUT_BASE / "coal"

    def co_rule(idx: int, ly: dict[str, Any]) -> dict[str, Any]:
        cur_op = float(ly.get("opacity", 1.0))
        if idx in (7, 8, 9, 10):
            return {"template": METAL_TPL, "color": pal["ember"], "opacity": cur_op, "reset_levels": True}
        return {"template": CARBON_TPL, "color": pal["black"], "mat_tile": 2.4, "opacity": cur_op, "reset_levels": True}

    save_json(co_dir / "coal_body.mlsetup.json", build_mlsetup(CACHE_DIR / f"{Path(unity_ml).name}.json", f"{co_pref}\\coal_body.mlsetup", co_rule))
    save_json(co_dir / "coal_body.mesh.json", build_mesh(CACHE_DIR / "w_handgun__constitutional_unity__base1_01.mesh.json", f"{co_pref}\\coal_body.mesh", f"{co_pref}\\coal_body.mlsetup", emissive_rgb=(255, 65, 20), emissive_ev=12.0))
    save_json(co_dir / "coal_mag.mesh.json", build_mesh(CACHE_DIR / "w_handgun__constitutional_liberty__mag_std_01.mesh.json", f"{co_pref}\\coal_mag.mesh", f"{co_pref}\\coal_body.mlsetup"))
    save_json(co_dir / "coal_mag_empty.mesh.json", build_mesh(CACHE_DIR / "w_handgun__constitutional_liberty__mag_stdr_01.mesh.json", f"{co_pref}\\coal_mag_empty.mesh", f"{co_pref}\\coal_body.mlsetup"))

    co_swaps = {
        "w_handgun__constitutional_unity__base1_01.mesh": f"{co_pref}\\coal_body.mesh",
        "w_handgun__constitutional_liberty__mag_std_01.mesh": f"{co_pref}\\coal_mag.mesh",
        "w_handgun__constitutional_liberty__mag_stdr_01.mesh": f"{co_pref}\\coal_mag_empty.mesh",
    }
    save_json(co_dir / "coal.app.json", build_default_app(CACHE_DIR / "w_handgun__constitutional_unity.app.json", f"{co_pref}\\coal.app", co_swaps))
    save_json(co_dir / "coal_base1.app.json", build_default_app(CACHE_DIR / "w_handgun__constitutional_unity__base1_01.app.json", f"{co_pref}\\coal_base1.app", co_swaps))
    save_json(co_dir / "coal_mag.app.json", build_default_app(CACHE_DIR / "w_handgun__constitutional_unity__mag_std_01.app.json", f"{co_pref}\\coal_mag.app", co_swaps))
    save_json(co_dir / "coal_mag_empty.app.json", build_default_app(CACHE_DIR / "w_handgun__constitutional_unity__mag_stdr_01.app.json", f"{co_pref}\\coal_mag_empty.app", co_swaps))

    # ------------------------------------------------------------------
    # 4. ArchiveXL factory santa_items.csv.json
    # ------------------------------------------------------------------
    tpl_csv = WORKSPACE_ROOT / "mods" / "project_icarus" / "wolvenkit_src" / "archive" / "project_icarus" / "factories" / "icarus_items.csv.json"
    csv_doc = json.loads(tpl_csv.read_text(encoding="utf-8"))
    csv_doc["Header"]["ArchiveFileName"] = "santa_v2077\\factories\\santa_items.csv"
    csv_doc["Data"]["RootChunk"]["compiledData"] = [
        ["santa_candycane_app", f"{cc_pref}\\candycane.app", "false"],
        ["santa_candycane_base1_app", f"{cc_pref}\\candycane_base1.app", "false"],
        ["santa_candycane_mag_app", f"{cc_pref}\\candycane_mag.app", "false"],
        ["santa_candycane_mag_empty_app", f"{cc_pref}\\candycane_mag_empty.app", "false"],
        ["santa_treelmg_app", f"{tr_pref}\\tannenbaum.app", "false"],
        ["santa_treelmg_base1_app", f"{tr_pref}\\tannenbaum_base1.app", "false"],
        ["santa_treelmg_rcv1_app", f"{tr_pref}\\tannenbaum_rcv1.app", "false"],
        ["santa_treelmg_mag_empty_app", f"{tr_pref}\\tannenbaum_mag_empty.app", "false"],
        ["santa_coal_app", f"{co_pref}\\coal.app", "false"],
        ["santa_coal_base1_app", f"{co_pref}\\coal_base1.app", "false"],
        ["santa_coal_mag_app", f"{co_pref}\\coal_mag.app", "false"],
        ["santa_coal_mag_empty_app", f"{co_pref}\\coal_mag_empty.app", "false"],
    ]
    save_json(FACTORY_JSON, csv_doc)

    cnt = sum(1 for p in OUT_BASE.rglob("*.json"))
    print(f"[DONE] Generated {cnt} holiday weapon CR2W JSONs + santa_items.csv.json (0 ep1 refs)!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
