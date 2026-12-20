# -*- coding: utf-8 -*-
"""
generate_full_storyboard.py — Generates the complete 24-page bilingual (ES & EN)
storyboard for S.A.N.T.A. v2.077 Graphic Novel (mods/santa_v2077/comic/comic_storyboard.json).

Uses verified HUD-free timestamps from Cyberpunk2077 2026-12-20 04-25-04-780.mp4,
canonical CHARACTER_BIBLE locks for every recurring character (santa, ricky, barbara, v),
non-consecutive layouts, authentic ES & EN dialogue straight from the mod, and
https://videotutoriales.com/ on the back cover.
"""

from __future__ import annotations

import json
from pathlib import Path

OUT_JSON = Path(__file__).resolve().parent / "comic_storyboard.json"


def _p(
    frame_id: str,
    ts: float,
    crop: list[float],
    prompt_b: str,
    balloons: list[dict],
    *,
    preset: str = "day_ink",
    chars: list[str] | None = None,
    gamma: float = 1.14,
    anchor: list[float] | None = None,
    strength: float | None = None,
    control: float | None = None,
    direct_sheet: str | None = None,
) -> dict:
    d: dict = {
        "frame_id": frame_id,
        "source": "P1",
        "ts": ts,
        "crop": crop,
        "anchor": anchor or [0.5, 0.36],
        "characters": chars or [],
        "preset": preset,
        "gamma": gamma,
        "prompt_b": prompt_b,
        "balloons": balloons,
    }
    if strength is not None:
        d["strength"] = strength
    if control is not None:
        d["control"] = control
    if direct_sheet:
        d["direct_sheet"] = direct_sheet
    return d


def _b(
    bid: str,
    btype: str,
    pos: list[float],
    es: str,
    en: str,
    *,
    speaker: str = "",
    max_w: float = 0.44,
    font_px: int = 10,
    tail: list[float] | None = None,
    curve: float = 0.16,
    tone: str | None = None,
    show_tag: bool = False,
) -> dict:
    d: dict = {
        "id": bid,
        "type": btype,
        "pos": pos,
        "max_w": max_w,
        "font_px": font_px,
        "text": {"es": es, "en": en},
    }
    if speaker:
        d["speaker"] = speaker
    if tail is not None:
        d["tail"] = tail
        d["curve"] = curve
    if tone:
        d["tone"] = tone
    if show_tag:
        d["show_tag"] = True
    return d


def build_storyboard() -> dict:
    pages: list[dict] = []

    # ── P01: FRONT COVER (Dark) ──────────────────────────────────────────────
    pages.append({
        "id": "p01_cover",
        "layout": "cover_full_bleed",
        "dark_paper": True,
        "hide_page_num": True,
        "chrome": {
            "kind": "front_cover",
            "issue": {"es": "ARCHIVO #03 · NOVELA GRÁFICA COMPLETA", "en": "ARCHIVE #03 · COMPLETE GRAPHIC NOVEL"},
            "series": {"es": "ARCHIVOS DE NIGHT CITY · THE GLEN", "en": "NIGHT CITY ARCHIVES · THE GLEN"},
            "title": {"es": "S.A.N.T.A. v2.077", "en": "S.A.N.T.A. v2.077"},
            "subtitle": {"es": "COMEDIA NEGRA NAVIDEÑA EN NIGHT CITY", "en": "HOLIDAY DARK COMEDY IN NIGHT CITY"},
            "tagline": {
                "es": "En Night City nadie regala nada… hasta que un chip publicitario de 2055 se queda atascado en la cabeza de un actor callejero.",
                "en": "In Night City nobody gives anything away… until a busted 2055 promo chip gets stuck inside a street actor's skull.",
            },
            "badge": {"es": "3 FINALES · EDICIÓN BILINGÜE ES/EN", "en": "3 ENDINGS · BILINGUAL ES/EN EDITION"},
        },
        "panels": [
            _p("cov_santa", 478.0, [0.20, 0.04, 0.78, 0.84],
               "iconic heroic cyberpunk Santa Claus in sunny neon Night City plaza, crisp red coat and white beard",
               [], preset="cover_heroic", chars=["santa"], gamma=1.16, strength=0.34, control=0.83, anchor=[0.5, 0.42]),
        ],
    })

    # ── P02: DOSSIER CAST (Light) ────────────────────────────────────────────
    pages.append({
        "id": "p02_dossier",
        "layout": "dossier_cast",
        "page_num": 2,
        "running_head": {"es": "EXPEDIENTE KRINGLEOS v2.077 // THE GLEN", "en": "KRINGLEOS v2.077 DOSSIER // THE GLEN"},
        "chrome": {
            "kind": "dossier_header",
            "heading": {"es": "DRAMATIS PERSONAE", "en": "DRAMATIS PERSONAE"},
            "subheading": {
                "es": "Un actor desesperado. Una IA que odia las cuotas. Un fixer al borde de la ruina. Y una abogada con rifles.",
                "en": "One desperate actor. An AI that hates ad quotas. A ruined fixer. And a lawyer with rifles.",
            },
            "card_labels": [
                {"name": "NICOLÁS NOEL / S.A.N.T.A.", "role": {"es": "Actor callejero con chip KringleOS", "en": "Street actor with KringleOS chip"}},
                {"name": "RICKY GOYA", "role": {"es": "Agencia Goya Promos · Fixer", "en": "Goya Promos Agency · Fixer"}},
                {"name": "BÁRBARA CAT", "role": {"es": "Socia Directora · Liquidación", "en": "Managing Partner · Liquidation"}},
                {"name": "V", "role": {"es": "Mercenario en Night City", "en": "Night City Mercenary"}},
            ],
        },
        "panels": [
            _p("dos_santa", 478.0, [0.0, 0.0, 1.0, 1.0], "santa sheet", [], direct_sheet="char_santa.png"),
            _p("dos_ricky", 254.0, [0.0, 0.0, 1.0, 1.0], "ricky sheet", [], direct_sheet="char_ricky.png"),
            _p("dos_barbara", 982.0, [0.0, 0.0, 1.0, 1.0], "barbara sheet", [], direct_sheet="char_barbara.png"),
            _p("dos_v", 1090.5, [0.0, 0.0, 1.0, 1.0], "v sheet", [], direct_sheet="char_v.png"),
            _p("dos_city", 160.0, [0.14, 0.06, 0.78, 0.78],
               "vibrant commercial crosswalk and skyline in The Glen district of Night City",
               [], preset="vista_wide", gamma=1.12),
        ],
    })

    # ── P03: PROLOGUE OPENER — RICKY HOLOCALL (Dark) ─────────────────────────
    pages.append({
        "id": "p03_holocall",
        "layout": "chapter_opener_3",
        "page_num": 3,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // LÍNEA COMERCIAL", "en": "PROLOGUE // AD LINE"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "PRÓLOGO", "en": "PROLOGUE"},
            "title": {"es": "BURRITOS GRATIS EN THE GLEN", "en": "FREE BURRITOS IN THE GLEN"},
            "location": {"es": "LÍNEA COMERCIAL · RICKY GOYA", "en": "AD LINE · RICKY GOYA"},
        },
        "panels": [
            _p("p03_0", 30.0, [0.14, 0.08, 0.78, 0.78],
               "dim cyberpunk alley corridor at night with green holographic glow and incoming holocall",
               [_b("b03_0", "caption", [0.05, 0.08], "LÍNEA COMERCIAL // THE GLEN — 03:14 AM.", "AD LINE // THE GLEN — 03:14 AM.", max_w=0.45)],
               preset="night_ink"),
            _p("p03_1", 38.0, [0.14, 0.08, 0.76, 0.78],
               "neon corridor illuminated by green vending screens in Night City",
               [_b("b03_1", "speech", [0.08, 0.12], "¡V! Un actor con un chip barato de 2055 está regalando burritos en The Glen.",
                   "V! An actor with a cheap 2055 chip is handing out free burritos in The Glen.",
                   speaker="RICKY", show_tag=True, max_w=0.80)],
               preset="night_ink"),
            _p("p03_2", 44.0, [0.14, 0.08, 0.76, 0.78],
               "cyberpunk mercenary approaching brightly lit plaza exit",
               [_b("b03_2", "speech", [0.08, 0.12], "Kiroshi y Militech me van a freír vivo. Pásate por la plaza… pago ocho mil edies.",
                   "Kiroshi and Militech will fry me alive. Swing by the plaza… pays eight grand.",
                   speaker="RICKY", show_tag=True, max_w=0.80)],
               preset="night_ink"),
        ],
    })

    # ── P04: ACT I — RICKY IN THE GLEN (Light) ───────────────────────────────
    pages.append({
        "id": "p04_act1_ricky",
        "layout": "dialogue_4_story",
        "page_num": 4,
        "running_head": {"es": "ACTO I // RICKY «CHOLLOS» GOYA", "en": "ACT I // RICKY 'BARGAINS' GOYA"},
        "panels": [
            _p("p04_0", 160.0, [0.14, 0.06, 0.78, 0.78],
               "wide bright cyberpunk commercial district plaza with yellow walkways and shops",
               [_b("b04_0", "caption", [0.04, 0.08], "HEYWOOD · THE GLEN. LA PLAZA COMERCIAL.", "HEYWOOD · THE GLEN. THE COMMERCIAL PLAZA.", max_w=0.45)],
               preset="vista_wide"),
            _p("p04_1", 242.0, [0.24, 0.05, 0.74, 0.79],
               "panicked ad fixer standing in front of yellow vending stalls",
               [_b("b04_1", "speech", [0.05, 0.07], "¡V! Por fin llegas. Me llega un burofax de Kiroshi con drones armados.",
                   "V! Finally. Kiroshi nearly sent a cease-and-desist on a drone.",
                   speaker="RICKY", show_tag=True, max_w=0.86, tail=[0.42, 0.36])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
            _p("p04_2", 254.0, [0.25, 0.05, 0.74, 0.79],
               "frustrated ad fixer gesturing nervously with hands",
               [_b("b04_2", "speech", [0.05, 0.07], "Ojalá fuera un ciberpsicópata. ¡Este es mucho peor: regala cosas gratis!",
                   "I wish he were a cyberpsycho. He's way worse: giving things away for free!",
                   speaker="RICKY", show_tag=True, max_w=0.86, tail=[0.48, 0.38])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
            _p("p04_3", 262.0, [0.22, 0.05, 0.76, 0.79],
               "stressed fixer pleading in neon commercial arcade",
               [_b("b04_3", "speech", [0.04, 0.08], "Descuentos del 100 % en NiCola y burritos. ¡Me demandan hasta las farolas!",
                   "100% discounts on NiCola and burritos. Even the streetlights want to sue me!",
                   speaker="RICKY", show_tag=True, max_w=0.52, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
        ],
    })

    # ── P05: KRINGLEOS BACKSTORY (Light) ─────────────────────────────────────
    pages.append({
        "id": "p05_kringleos",
        "layout": "asymmetric_4_hero_left",
        "page_num": 5,
        "running_head": {"es": "ACTO I // EL CONTRATO KRINGLEOS", "en": "ACT I // THE KRINGLEOS GIG"},
        "panels": [
            _p("p05_0", 278.0, [0.28, 0.04, 0.72, 0.79],
               "tall portrait of worried ad fixer explaining holiday marketing disaster",
               [_b("b05_0", "speech", [0.05, 0.06], "Era una campaña holográfica de Navidad. Le metimos un chip barato de 2055… y la empresa quebró el martes.",
                   "It was a holiday holo-promo! We slotted a cheap 2055 chip… and the vendor went bust on Tuesday.",
                   speaker="RICKY", show_tag=True, max_w=0.86, tail=[0.48, 0.34])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
            _p("p05_1", 285.0, [0.26, 0.05, 0.74, 0.78],
               "close shot of exasperated fixer sighing heavily",
               [_b("b05_1", "speech", [0.05, 0.07], "Se llama KringleOS. Y se quedó en bucle en su cráneo.",
                   "It's called KringleOS. Stuck looping in his skull.",
                   speaker="RICKY", show_tag=True, max_w=0.86, tail=[0.45, 0.36])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
            _p("p05_2", 295.0, [0.26, 0.05, 0.74, 0.78],
               "fixer nervously making a deal gesture",
               [_b("b05_2", "speech", [0.05, 0.07], "Ocho mil edies. Nada de explosivos. Solo… paz comercial.",
                   "Eight grand. No explosives. Just… retail peace.",
                   speaker="RICKY", show_tag=True, max_w=0.86, tail=[0.45, 0.36])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
            _p("p05_3", 305.0, [0.22, 0.05, 0.76, 0.79],
               "fixer pointing toward distant turquoise vending machine in plaza",
               [_b("b05_3", "speech", [0.04, 0.08], "Empieza por esa máquina de burritos. Lleva toda la mañana insultando clientes en tono festivo.",
                   "Start with that burrito machine. It's been insulting customers in a jolly tone all morning.",
                   speaker="RICKY", show_tag=True, max_w=0.52, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["ricky"], gamma=1.22, strength=0.33, control=0.84),
        ],
    })

    # ── P06: POSSESSED BURRITO MACHINE (Light) ────────────────────────────────
    pages.append({
        "id": "p06_burrito",
        "layout": "dialogue_5_top_wide",
        "page_num": 6,
        "running_head": {"es": "ACTO I-B // MÁQUINA DE BURRITOS", "en": "ACT I-B // BURRITO MACHINE"},
        "panels": [
            _p("p06_0", 312.0, [0.16, 0.06, 0.78, 0.79],
               "turquoise glowing cyberpunk burrito vending machine on street corner",
               [_b("b06_0", "caption", [0.04, 0.08], "PISTA 1/3 · MÁQUINA EXPENDEDORA «IT'S BIG».", "CLUE 1/3 · «IT'S BIG» VENDING MACHINE.", max_w=0.44)]),
            _p("p06_1", 320.0, [0.18, 0.08, 0.74, 0.78],
               "bright glowing vending machine screen displaying oversized burrito ad",
               [_b("b06_1", "speech", [0.05, 0.07], "¡Ho-ho-hola, ciudadano sin saldo! 100 % descuento emocional.",
                   "Ho-ho-hello, low-balance citizen! 100% emotional discount.",
                   speaker="EXPENDEDORA", show_tag=True, max_w=0.86)]),
            _p("p06_2", 326.0, [0.18, 0.08, 0.74, 0.78],
               "close view of vending keypad and neon slot",
               [_b("b06_2", "speech", [0.05, 0.07], "Acepta nuestras cookies 99 años para la salsa picante.",
                   "Accept our cookies for 99 years to unlock mild sauce.",
                   speaker="VENDING", show_tag=True, max_w=0.86)]),
            _p("p06_3", 331.0, [0.18, 0.08, 0.74, 0.78],
               "glitching green speaker grill on vending machine",
               [_b("b06_3", "speech", [0.05, 0.07], "[★CASCABEL★] Estoy en la plazoleta suroeste. No pulses villancicos.",
                   "[★JINGLE★] I'm in the southwest plaza. Don't press the carol button.",
                   speaker="SANTA", show_tag=True, max_w=0.86)]),
            _p("p06_4", 334.0, [0.16, 0.06, 0.76, 0.79],
               "cyberpunk plaza street stretching toward next clue terminal",
               [_b("b06_4", "caption", [0.06, 0.09], "…Y en ese instante empezaron a sonar villancicos por toda la plaza.",
                   "…And right then, synth carols started blasting across the whole plaza.", max_w=0.82)]),
        ],
    })

    # ── P07: NAUGHTY LIST & CLUES (Light) ────────────────────────────────────
    pages.append({
        "id": "p07_clues",
        "layout": "grid_4_classic",
        "page_num": 7,
        "running_head": {"es": "ACTO I-B // LA LISTA DE NIÑOS MALOS", "en": "ACT I-B // THE NAUGHTY LIST"},
        "panels": [
            _p("p07_0", 340.0, [0.16, 0.08, 0.76, 0.79],
               "blue and white retro data terminal box on plaza pavement",
               [_b("b07_0", "caption", [0.05, 0.07], "PISTA 2/3 · TERMINAL DE LA LISTA.", "CLUE 2/3 · NAUGHTY LIST TERMINAL.", max_w=0.84)]),
            _p("p07_1", 344.0, [0.18, 0.08, 0.76, 0.79],
               "glowing terminal screen with corporate warning logo",
               [_b("b07_1", "speech", [0.05, 0.08], "«1. Adam Smasher: exceso de plomo bajo el árbol. 2. Yorinobu Arasaka.»",
                   "\"1. Adam Smasher: excessive lead under the tree. 2. Yorinobu Arasaka.\"",
                   speaker="V", show_tag=True, max_w=0.86)]),
            _p("p07_2", 350.0, [0.16, 0.08, 0.76, 0.79],
               "abandoned motivational gift case beside industrial AC vents",
               [_b("b07_2", "speech", [0.05, 0.08], "Una factura de alquiler en Do Mayor. Ya sé dónde buscar.",
                   "A rent invoice in C major. Time to find Nicholas.",
                   speaker="V", show_tag=True, max_w=0.86)]),
            _p("p07_3", 385.0, [0.14, 0.08, 0.78, 0.78],
               "wide sunlit boulevard stairs leading toward southwest plaza",
               [_b("b07_3", "caption", [0.05, 0.08], "LA PLAZOLETA SUROESTE · THE GLEN.", "SOUTHWEST PLAZA · THE GLEN.", max_w=0.80)],
               preset="vista_wide"),
        ],
    })

    # ── P08: ACT II OPENER — MEET SANTA (Light) ──────────────────────────────
    pages.append({
        "id": "p08_act2_reveal",
        "layout": "chapter_opener_3",
        "page_num": 8,
        "running_head": {"es": "ACTO II // NICOLÁS NOEL", "en": "ACT II // NICHOLAS NOEL"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO II", "en": "ACT II"},
            "title": {"es": "S.A.N.T.A. v2.077", "en": "S.A.N.T.A. v2.077"},
            "location": {"es": "PLAZOLETA SUROESTE · THE GLEN", "en": "SOUTHWEST PLAZA · THE GLEN"},
        },
        "panels": [
            _p("p08_0", 398.0, [0.22, 0.06, 0.78, 0.80],
               "full view of cyberpunk Santa Claus standing in sunny plaza with palm trees and neon signs",
               [_b("b08_0", "speech", [0.05, 0.25], "¡Ho-ho-hola, cliente potencial! Iniciando escaneo óptico Kiroshi… ¡es gratis!",
                   "Ho-ho-hello, valued consumer! Initiating Kiroshi optical scan… it's free!",
                   speaker="SANTA", show_tag=True, max_w=0.45, tail=[0.55, 0.42])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84, anchor=[0.65, 0.14]),
            _p("p08_1", 404.0, [0.40, 0.04, 0.79, 0.80],
               "Santa Claus posing proudly with hands on hips",
               [_b("b08_1", "speech", [0.05, 0.07], "Estrés: 98 %. Homicidios: excesivo. ¡Te toca carbón táctico!",
                   "Stress: 98%. Homicides: excessive. Military-grade tactical coal!",
                   speaker="SANTA", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85, anchor=[0.68, 0.12]),
            _p("p08_2", 411.0, [0.40, 0.04, 0.79, 0.80],
               "Santa Claus squinting through glowing right-eye cyan visor",
               [_b("b08_2", "caption", [0.05, 0.08], "Y ENTONCES CAMBIA LA VOZ.", "AND THEN THE VOICE CHANGES.", max_w=0.78)],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85, anchor=[0.68, 0.12]),
        ],
    })

    # ── P09: NICHOLAS RANT (Light) ───────────────────────────────────────────
    pages.append({
        "id": "p09_nicolas_rant",
        "layout": "dialogue_4_story",
        "page_num": 9,
        "running_head": {"es": "ACTO II // EL ACTOR ATRAPADO", "en": "ACT II // THE TRAPPED ACTOR"},
        "panels": [
            _p("p09_0", 422.0, [0.34, 0.04, 0.80, 0.78],
               "weary older Santa Claus gesturing desperately with open hands",
               [_b("b09_0", "speech", [0.04, 0.08], "V, sácame esta [★CASCABEL★] basura del cráneo. Me llamo Nicolás Noel.",
                   "V, get this [★JINGLE★] junk out of my skull. Name's Nicholas Noel.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.48, tail=[0.58, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85, anchor=[0.70, 0.14]),
            _p("p09_1", 427.0, [0.38, 0.04, 0.79, 0.80],
               "frustrated older Santa throwing hands up in exasperation",
               [_b("b09_1", "speech", [0.05, 0.07], "Estaba condenado desde el registro civil.",
                   "I was doomed at the birth registry.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85, anchor=[0.70, 0.12]),
            _p("p09_2", 432.0, [0.38, 0.04, 0.79, 0.80],
               "exhausted Santa rubbing temples under red hat",
               [_b("b09_2", "speech", [0.05, 0.07], "¡Tres semanas sin soltar un taco por el filtro [★CASCABEL★] parental!",
                   "Three weeks without a swear word because of the [★JINGLE★] filter!",
                   speaker="NICOLÁS", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85, anchor=[0.70, 0.12]),
            _p("p09_3", 445.0, [0.18, 0.04, 0.78, 0.80],
               "Santa suddenly smiling brightly with robotic enthusiasm",
               [_b("b09_3", "speech", [0.04, 0.08], "¡Error técnico! Solo soy una inteligencia festiva con licencia caducada desde 2058.",
                   "Technical error! Merely a festive AI with a license expired since 2058.",
                   speaker="SANTA", show_tag=True, max_w=0.50, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
        ],
    })

    # ── P10: TWO MINDS & KIROSHI MONOCLE (Light) ─────────────────────────────
    pages.append({
        "id": "p10_monocle",
        "layout": "asymmetric_4_hero_right",
        "page_num": 10,
        "running_head": {"es": "ACTO II // MONÓCULO Y LED", "en": "ACT II // MONOCLE & LED"},
        "panels": [
            _p("p10_0", 455.0, [0.18, 0.04, 0.78, 0.80],
               "Santa Claus looking melancholic amid busy Night City pedestrians",
               [_b("b10_0", "speech", [0.04, 0.08], "Me obligan a sonreír cada vez que detecto tristeza humana. En Night City eso pasa 4.000 veces por minuto.",
                   "I'm forced to smile at human sadness. In Night City that happens 4,000 times a minute.",
                   speaker="SANTA", show_tag=True, max_w=0.52, tail=[0.52, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
            _p("p10_1", 466.0, [0.22, 0.04, 0.76, 0.80],
               "Santa Claus glancing aside in deadpan sarcasm",
               [_b("b10_1", "speech", [0.05, 0.07], "Ayuda.", "Help.", speaker="NICOLÁS", show_tag=True, max_w=0.60)],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
            _p("p10_2", 474.0, [0.22, 0.04, 0.76, 0.80],
               "close shot of Santa's glowing cyan Kiroshi monocle visor",
               [_b("b10_2", "speech", [0.05, 0.07], "Dijeron holo-renos. Solo proyecta facturas de Militech.",
                   "Promised holo-reindeer. Only shows Militech bills.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["santa"], strength=0.32, control=0.85),
            _p("p10_3", 482.0, [0.22, 0.03, 0.76, 0.82],
               "tall portrait of cyberpunk Santa, single right-eye cyan visor, bare left eye",
               [_b("b10_3", "speech", [0.05, 0.06], "¡El LED rojo indica moral corporativa al 0 %! ¡Feliz Navidad!",
                   "The red LED means corporate morality at 0%! Merry Christmas!",
                   speaker="SANTA", show_tag=True, max_w=0.86, tail=[0.48, 0.32])],
               preset="dialogue_clean", chars=["santa"], strength=0.27, control=0.87, anchor=[0.50, 0.14]),
        ],
    })

    # ── P11: DON'T RIP IT OUT HOT (Light) ────────────────────────────────────
    pages.append({
        "id": "p11_mission_brief",
        "layout": "cinema_widescreen_3",
        "page_num": 11,
        "running_head": {"es": "ACTO II // EL PLAN DE RESCATE", "en": "ACT II // THE RESCUE PLAN"},
        "panels": [
            _p("p11_0", 494.0, [0.16, 0.04, 0.78, 0.79],
               "Santa explaining urgently with commercial billboards behind him",
               [_b("b11_0", "speech", [0.04, 0.08], "No me desconectes aquí. El relé sur me inyecta anuncios cada sesenta segundos.",
                   "Can't unplug me here. That south relay blasts spam into my buffer every sixty seconds.",
                   speaker="SANTA", show_tag=True, max_w=0.52, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
            _p("p11_1", 504.0, [0.16, 0.04, 0.78, 0.79],
               "older Santa looking worried with clenched fists",
               [_b("b11_1", "speech", [0.04, 0.08], "Si me lo arrancan en caliente… oiré villancicos en el coma.",
                   "Rip the chip out hot… and I'll hear jingles in my coma.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.48, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
            _p("p11_2", 514.0, [0.16, 0.04, 0.78, 0.79],
               "Santa pointing down the street with defiant grin",
               [_b("b11_2", "speech", [0.04, 0.08], "Primero corta los dispositivos que me rastrean. ¡Y cuidado con la abogada de las marcas!",
                   "Shut down the nodes tracking me first. And watch out for the trademark lawyer!",
                   speaker="NICOLÁS", show_tag=True, max_w=0.52, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["santa"], strength=0.33, control=0.84),
        ],
    })

    # ── P12: ACT II-A — PHILANTHROPIST ATM COMBAT (Light) ────────────────────
    pages.append({
        "id": "p12_atm_combat",
        "layout": "action_diagonal_4",
        "page_num": 12,
        "running_head": {"es": "ACTO II-A // EL CAJERO FILÁNTROPO", "en": "ACT II-A // PHILANTHROPIST ATM"},
        "panels": [
            _p("p12_0", 594.0, [0.14, 0.06, 0.78, 0.78],
               "green tactical scanner mode eyeing armed scavengers around glowing ATM",
               [_b("b12_0", "caption", [0.04, 0.08], "CAJERO FILÁNTROPO · CARROÑEROS OPORTUNISTAS.", "PHILANTHROPIST ATM · OPPORTUNISTIC SCAVS.", max_w=0.48)],
               preset="action_high"),
            _p("p12_1", 601.0, [0.14, 0.06, 0.78, 0.78],
               "cyberpunk gunfight erupting in alley beside white van and crates",
               [_b("b12_1", "speech", [0.05, 0.08], "¡Atracar a Papá Noel! Solo en Heywood.", "Mugging Santa Claus… only in Heywood.", speaker="V", show_tag=True, max_w=0.80)],
               preset="action_high"),
            _p("p12_2", 609.0, [0.14, 0.06, 0.78, 0.78],
               "dynamic first-person rifle shot hitting scavenger near yellow walkway",
               [], preset="action_high"),
            _p("p12_3", 616.0, [0.14, 0.06, 0.78, 0.78],
               "clearing the alley beside stacked shipping boxes",
               [_b("b12_3", "caption", [0.04, 0.08], "ZONA DESPEJADA.", "AREA CLEAR.", max_w=0.30)],
               preset="action_high"),
        ],
    })

    # ── P13: ATM DIAGNOSTIC LOG (Light) ──────────────────────────────────────
    pages.append({
        "id": "p13_atm_log",
        "layout": "dialogue_4_story",
        "page_num": 13,
        "running_head": {"es": "ACTO II-A // FACTURAS BORRADAS", "en": "ACT II-A // WIPED BILLS"},
        "panels": [
            _p("p13_0", 624.0, [0.14, 0.08, 0.78, 0.78],
               "hacked ATM terminal screen glowing softly after firefight",
               [_b("b13_0", "speech", [0.04, 0.08], "No estaba robando edies… ¡estaba borrando facturas médicas!",
                   "It wasn't stealing eddies… it was wiping medical bills!",
                   speaker="V", show_tag=True, max_w=0.50)],
               preset="day_ink"),
            _p("p13_1", 630.0, [0.16, 0.08, 0.76, 0.78],
               "white utility van and warm sunlight across empty street",
               [_b("b13_1", "speech", [0.05, 0.08], "Todo niño merece un pulmón que no sea de suscripción.",
                   "Every kid deserves lungs without a subscription fee.",
                   speaker="SANTA", show_tag=True, max_w=0.86)]),
            _p("p13_2", 636.0, [0.16, 0.08, 0.76, 0.78],
               "cargo boxes beside ATM kiosk in quiet alley",
               [_b("b13_2", "speech", [0.05, 0.08], "El chip tiene más corazón que toda mi agencia junta.",
                   "That chip has more heart than my entire agency.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.86)]),
            _p("p13_3", 642.0, [0.14, 0.08, 0.78, 0.78],
               "exit path opening toward bright plaza",
               [_b("b13_3", "caption", [0.04, 0.08], "SIGUIENTE PARADA: EL QUIOSCO DE CONFESIONES.", "NEXT STOP: THE CONFESSION KIOSK.", max_w=0.50)]),
        ],
    })

    # ── P14: ACT II-B — CONFESSION KIOSK (Light) ─────────────────────────────
    pages.append({
        "id": "p14_confession",
        "layout": "dialogue_5_mid_wide",
        "page_num": 14,
        "running_head": {"es": "ACTO II-B // QUIOSCO DE CONFESIONES", "en": "ACT II-B // CONFESSION KIOSK"},
        "panels": [
            _p("p14_0", 660.0, [0.16, 0.08, 0.76, 0.78],
               "alley wall graffiti framing glowing corporate confession kiosk",
               [_b("b14_0", "speech", [0.05, 0.07], "¡Confiesa un pecado corporativo por una NiCola!",
                   "Confess a corporate sin for a free NiCola!",
                   speaker="ALTAVOZ", show_tag=True, max_w=0.86)]),
            _p("p14_1", 670.0, [0.16, 0.08, 0.76, 0.78],
               "retro ad box with glowing red and white sides",
               [_b("b14_1", "speech", [0.05, 0.07], "Corta el cable azul… ¡en Night City todos son rojos!",
                   "Cut the blue wire… in Night City they're all red!",
                   speaker="SANTA", show_tag=True, max_w=0.86)]),
            _p("p14_2", 685.0, [0.16, 0.06, 0.78, 0.78],
               "wide view of brightly lit advertisement kiosk panel 'Every Night'",
               [_b("b14_2", "caption", [0.04, 0.08], "FUSIBLE 1/2 Y FUSIBLE 2/2 DESACTIVADOS — CERO TIROS, MÁXIMA COMEDIA.",
                   "FUSE 1/2 & FUSE 2/2 DISABLED — ZERO SHOTS, MAXIMUM COMEDY.", max_w=0.58)]),
            _p("p14_3", 696.0, [0.16, 0.08, 0.76, 0.78],
               "close shot of kiosk circuit side panel",
               [_b("b14_3", "speech", [0.05, 0.07], "Purga ejecutada. Una máquina menos dando la chapa.",
                   "Purge complete. One less nagging machine.",
                   speaker="V", show_tag=True, max_w=0.84)]),
            _p("p14_4", 708.0, [0.16, 0.08, 0.76, 0.78],
               "painted street wall beyond cleared kiosk",
               [_b("b14_4", "speech", [0.05, 0.07], "Ahora apaga ese repetidor… ¡se me derrite la corteza!",
                   "Now kill that repeater… my cortex is melting!",
                   speaker="NICOLÁS", show_tag=True, max_w=0.84)]),
        ],
    })

    # ── P15: ACT II-C — CAROL REPEATER (Light) ───────────────────────────────
    pages.append({
        "id": "p15_carol_repeater",
        "layout": "grid_4_classic",
        "page_num": 15,
        "running_head": {"es": "ACTO II-C // REPETIDOR DE VILLANCICOS", "en": "ACT II-C // CAROL REPEATER"},
        "panels": [
            _p("p15_0", 768.0, [0.14, 0.08, 0.78, 0.78],
               "commercial boulevard approaching loud carol repeater unit",
               [_b("b15_0", "speech", [0.05, 0.08], "♫ ¡Cascabeles, drones y Militech en 48 cuotas! ♫",
                   "♫ Jingle drones, jingle drones, Militech all the way! ♫",
                   speaker="PA", show_tag=True, max_w=0.86)]),
            _p("p15_1", 780.0, [0.16, 0.08, 0.76, 0.79],
               "heavy metal broadcast terminal under steel railing",
               [_b("b15_1", "speech", [0.05, 0.08], "Apaga las dos balizas antes de que me dure hasta 2088.",
                   "Kill both beacons before that tune haunts us till 2088.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.86)]),
            _p("p15_2", 792.0, [0.16, 0.08, 0.76, 0.79],
               "broadcast terminal flickering off in dusty sunlight",
               [_b("b15_2", "caption", [0.05, 0.08], "BALIZAS 2/2 OFFLINE. SILENCIO.", "BEACONS 2/2 OFFLINE. SILENCE.", max_w=0.80)]),
            _p("p15_3", 806.0, [0.16, 0.08, 0.76, 0.79],
               "quiet calm street view with carol repeater powered down",
               [_b("b15_3", "speech", [0.05, 0.08], "Silencio al fin. Y me llevo el Manual de Supervivencia.",
                   "Silence at last. Grabbing the Survival Manual shard.",
                   speaker="V", show_tag=True, max_w=0.86)]),
        ],
    })

    # ── P16: ACT II-D — BRAND REPO AGENTS (Light) ────────────────────────────
    pages.append({
        "id": "p16_repo_agents",
        "layout": "action_diagonal_4",
        "page_num": 16,
        "running_head": {"es": "ACTO II-D // PAQUETE EMBARGADO", "en": "ACT II-D // SEIZED PARCEL"},
        "panels": [
            _p("p16_0", 858.0, [0.14, 0.06, 0.78, 0.78],
               "open wide plaza street leading to corporate repo barricade",
               [_b("b16_0", "caption", [0.04, 0.08], "LISTA DE NIÑOS BUENOS · AGENTES DE EMBARGO.", "NICE LIST · BRAND REPO AGENTS.", max_w=0.48)],
               preset="action_high"),
            _p("p16_1", 866.0, [0.14, 0.06, 0.78, 0.78],
               "dynamic firefight around parked corporate sedan and barriers",
               [_b("b16_1", "speech", [0.05, 0.08], "Agentes armados por una caja con lazo rojo…",
                   "Armed repo agents over a parcel with a red ribbon…",
                   speaker="V", show_tag=True, max_w=0.82)],
               preset="action_high"),
            _p("p16_2", 880.0, [0.14, 0.06, 0.78, 0.78],
               "close action shot advancing behind concrete blocks",
               [], preset="action_high"),
            _p("p16_3", 894.0, [0.14, 0.06, 0.78, 0.78],
               "recovering final Nice List gift case containing liquidation order",
               [_b("b16_3", "caption", [0.04, 0.08], "SHARD ENCONTRADO: ORDEN DE LIQUIDACIÓN TOTAL.", "SHARD FOUND: FULL LIQUIDATION ORDER.", max_w=0.52)],
               preset="action_high"),
        ],
    })

    # ── P17: ACT III OPENER — RELAY COURTYARD (Light) ────────────────────────
    pages.append({
        "id": "p17_act3_open",
        "layout": "chapter_opener_3",
        "page_num": 17,
        "running_head": {"es": "ACTO III // EL PATIO DEL RELÉ", "en": "ACT III // RELAY COURTYARD"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO III", "en": "ACT III"},
            "title": {"es": "ABOGADOS ARMADOS", "en": "ARMED LAWYERS"},
            "location": {"es": "PATIO DEL RELÉ · BÁRBARA CAT", "en": "AD RELAY COURTYARD · BARBARA CAT"},
        },
        "panels": [
            _p("p17_0", 912.0, [0.14, 0.06, 0.78, 0.78],
               "shadowed industrial courtyard entrance framed by stacked crates",
               [_b("b17_0", "caption", [0.04, 0.08], "PATIO DEL RELÉ PUBLICITARIO · THE GLEN.", "AD RELAY COURTYARD · THE GLEN.", max_w=0.45)],
               preset="vista_wide"),
            _p("p17_1", 924.0, [0.14, 0.06, 0.78, 0.78],
               "corporate security firing in sunny courtyard behind barriers",
               [_b("b17_1", "speech", [0.05, 0.07], "¡Medidas cautelares en calibre nueve milímetros!",
                   "Provisional measures in nine-millimeter caliber!",
                   speaker="BÁRBARA", show_tag=True, max_w=0.84)],
               preset="action_high"),
            _p("p17_2", 934.0, [0.14, 0.06, 0.78, 0.78],
               "kinetic combat reload with red tactical pistol",
               [_b("b17_2", "speech", [0.05, 0.07], "¡Dale en los [★CASCABEL★] riñones, V!",
                   "Hit 'em in the [★JINGLE★] kidneys, V!",
                   speaker="NICOLÁS", show_tag=True, max_w=0.82)],
               preset="action_high"),
        ],
    })

    # ── P18: COURTYARD ASSAULT & CEASEFIRE (Light) ───────────────────────────
    pages.append({
        "id": "p18_courtyard_raid",
        "layout": "action_diagonal_4",
        "page_num": 18,
        "running_head": {"es": "ACTO III // ALTO EL FUEGO", "en": "ACT III // CEASEFIRE"},
        "panels": [
            _p("p18_0", 928.0, [0.14, 0.06, 0.78, 0.78],
               "first-person cyberpunk firefight pushing forward across plaza",
               [_b("b18_0", "speech", [0.05, 0.07], "¡Cliente insatisfecho en pasillo tres!",
                   "Dissatisfied customer in aisle three!",
                   speaker="SANTA", show_tag=True, max_w=0.78)],
               preset="action_high"),
            _p("p18_1", 938.0, [0.14, 0.06, 0.78, 0.78],
               "ducking beside steel shutter to sabotage relay node",
               [], preset="action_high"),
            _p("p18_2", 944.0, [0.14, 0.06, 0.78, 0.78],
               "disabling second ad node to force ceasefire",
               [_b("b18_2", "speech", [0.05, 0.08], "Abogados armados custodiando un relé… clásica Night City.",
                   "Armed lawyers guarding an ad relay… classic Night City.",
                   speaker="V", show_tag=True, max_w=0.84)],
               preset="action_high"),
            _p("p18_3", 950.0, [0.14, 0.06, 0.78, 0.78],
               "courtyard quieting down as lone corporate woman waits near console",
               [_b("b18_3", "caption", [0.04, 0.08], "ESCOLTA NEUTRALIZADA. ALTO EL FUEGO.", "ESCORT DOWN. CEASEFIRE.", max_w=0.44)],
               preset="day_ink"),
        ],
    })

    # ── P19: BARBARA CAT CONFRONTATION (Light) ───────────────────────────────
    pages.append({
        "id": "p19_barbara",
        "layout": "dialogue_4_story",
        "page_num": 19,
        "running_head": {"es": "ACTO III-B // BÁRBARA CAT", "en": "ACT III-B // BARBARA CAT"},
        "panels": [
            _p("p19_0", 958.0, [0.20, 0.02, 0.76, 0.78],
               "poised corporate lawyer woman standing calmly in empty courtyard",
               [_b("b19_0", "speech", [0.04, 0.08], "Vale, vale… alto el fuego. Mi tarifa no cubre morir en The Glen.",
                   "Fine, fine… ceasefire. My rate doesn't cover dying in The Glen.",
                   speaker="BÁRBARA", show_tag=True, max_w=0.48, tail=[0.50, 0.36])],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.04]),
            _p("p19_1", 964.0, [0.24, 0.03, 0.74, 0.79],
               "stern woman behind black sunglasses clasping hands formally",
               [_b("b19_1", "speech", [0.05, 0.07], "¿Vas a borrar a un actor por regalar un inhalador?",
                   "Erasing an actor over a free inhaler?",
                   speaker="V", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.08]),
            _p("p19_2", 972.0, [0.24, 0.02, 0.74, 0.79],
               "corporate executive tilting chin coldly",
               [_b("b19_2", "speech", [0.05, 0.07], "Si una IA regala medicinas gratis, ¡es competencia desleal!",
                   "If an AI gives free meds, that's unfair competition!",
                   speaker="BÁRBARA", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.06]),
            _p("p19_3", 979.0, [0.20, 0.02, 0.76, 0.78],
               "unflinching corporate woman negotiating amidst concrete pillars",
               [_b("b19_3", "speech", [0.04, 0.08], "Ricky Goya cree que solo intentas esquivar una demanda de Kiroshi.",
                   "Ricky Goya thinks you're just dodging a Kiroshi lawsuit.",
                   speaker="V", show_tag=True, max_w=0.50)],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.04]),
        ],
    })

    # ── P20: THE $12,000 OFFER (Light) ───────────────────────────────────────
    pages.append({
        "id": "p20_offer",
        "layout": "asymmetric_4_hero_left",
        "page_num": 20,
        "running_head": {"es": "ACTO III-B // EFICIENCIA FISCAL", "en": "ACT III-B // TAX EFFICIENCY"},
        "panels": [
            _p("p20_0", 983.0, [0.26, 0.02, 0.72, 0.79],
               "tall portrait of Barbara Cat calm and composed with dark glasses",
               [_b("b20_0", "speech", [0.05, 0.06], "Mi firma no firma la paz sin guantes. Si esa inteligencia sale gratis, mañana nadie paga.",
                   "My firm never signs peace without gloves. If it hands things out free, tomorrow nobody pays.",
                   speaker="BÁRBARA", show_tag=True, max_w=0.86, tail=[0.48, 0.34])],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.05]),
            _p("p20_1", 988.0, [0.24, 0.05, 0.74, 0.79],
               "Barbara gesturing politely toward relay console",
               [_b("b20_1", "speech", [0.05, 0.07], "Adelante, merc. La consola es suya.",
                   "Go ahead, merc. The console is yours.",
                   speaker="BÁRBARA", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["barbara"], strength=0.33, control=0.84),
            _p("p20_2", 993.0, [0.24, 0.05, 0.74, 0.79],
               "cold half-smile behind dark rectangular glasses",
               [_b("b20_2", "speech", [0.05, 0.07], "Recuerde nuestros doce mil edies.",
                   "Remember our twelve-thousand-eddie offer.",
                   speaker="BÁRBARA", show_tag=True, max_w=0.86)],
               preset="dialogue_clean", chars=["barbara"], strength=0.33, control=0.84),
            _p("p20_3", 1004.0, [0.16, 0.06, 0.78, 0.79],
               "glowing translucent holographic relay console standing in courtyard",
               [_b("b20_3", "caption", [0.04, 0.08], "CONSOLA DEL RELÉ PUBLICITARIO DESBLOQUEADA.", "AD RELAY CONSOLE UNLOCKED.", max_w=0.52)],
               preset="night_ink"),
        ],
    })

    # ── P21: ACT IV OPENER — 3 ENDINGS (Dark) ────────────────────────────────
    pages.append({
        "id": "p21_act4_console",
        "layout": "chapter_opener_3",
        "page_num": 21,
        "dark_paper": True,
        "running_head": {"es": "ACTO IV // TRES DESTINOS", "en": "ACT IV // THREE DESTINIES"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO IV", "en": "ACT IV"},
            "title": {"es": "EL ALGORITMO NAVIDEÑO", "en": "THE HOLIDAY ALGORITHM"},
            "location": {"es": "CONSOLA DEL RELÉ · 3 FINALES", "en": "RELAY CONSOLE · 3 ENDINGS"},
        },
        "panels": [
            _p("p21_0", 1010.0, [0.16, 0.06, 0.78, 0.78],
               "dramatic view of glowing orange-cyan relay console in courtyard",
               [_b("b21_0", "speech", [0.46, 0.22], "La partición está abierta, V. ¿Qué dicta tu algoritmo hoy?",
                   "The partition is open, V. What does your holiday algorithm dictate?",
                   speaker="SANTA", show_tag=True, max_w=0.48)],
               preset="night_ink"),
            _p("p21_1", 1018.0, [0.18, 0.06, 0.76, 0.68],
               "close glowing glass data screen showing neural split choices",
               [_b("b21_1", "caption", [0.05, 0.07], "OPCIÓN A: BORRAR A S.A.N.T.A. (+8.000 €$)\nOPCIÓN C: VENDER A BÁRBARA (+12.000 €$)",
                   "ENDING A: WIPE S.A.N.T.A. (+€$8,000)\nENDING C: SELL TO BARBARA (+€$12,000)", max_w=0.86)],
               preset="night_ink"),
            _p("p21_2", 1022.0, [0.18, 0.06, 0.76, 0.68],
               "illuminated holographic panel hovering with golden light",
               [_b("b21_2", "caption", [0.05, 0.07], "OPCIÓN B: SEPARARLOS. NICOLÁS LIBRE Y S.A.N.T.A. AL QUIOSCO 4.",
                   "ENDING B: SPLIT THEM. NICHOLAS FREE & S.A.N.T.A. TO KIOSK 4.", max_w=0.86)],
               preset="night_ink"),
        ],
    })

    # ── P22: ENDING B — FREE SPIRIT (Dark) ───────────────────────────────────
    pages.append({
        "id": "p22_ending_b",
        "layout": "cinema_widescreen_3",
        "page_num": 22,
        "dark_paper": True,
        "running_head": {"es": "FINAL B // ESPÍRITU LIBRE", "en": "ENDING B // FREE SPIRIT"},
        "panels": [
            _p("p22_0", 1032.0, [0.16, 0.06, 0.78, 0.79],
               "holographic relay screen glowing brightly as AI partition transfers",
               [_b("b22_0", "speech", [0.04, 0.08], "¡Transferencia completa! Sin anuncios, sin cuotas… ¡qué ancho de banda!",
                   "Transfer complete! No ads, no quotas… what bandwidth!",
                   speaker="SANTA", show_tag=True, max_w=0.50)],
               preset="night_ink"),
            _p("p22_1", 1052.0, [0.16, 0.06, 0.78, 0.79],
               "corporate woman standing beside glowing holographic relay console in sunlit courtyard",
               [_b("b22_1", "speech", [0.04, 0.08], "Me siento ligero. ¡Joder, qué paz! Creo que me quedaré con la barba.",
                   "I feel light. Damn, what peace! I might keep the beard.",
                   speaker="NICOLÁS", show_tag=True, max_w=0.48)],
               preset="dialogue_clean", chars=["barbara"], strength=0.32, control=0.85, anchor=[0.50, 0.14]),
            _p("p22_2", 1058.0, [0.14, 0.06, 0.78, 0.78],
               "public street billboards lighting up above quiet plaza",
               [_b("b22_2", "speech", [0.04, 0.08], "¡Desde hoy soy el espíritu libre del quiosco cuatro!",
                   "From today on, I'm the free spirit of kiosk four!",
                   speaker="SANTA", show_tag=True, max_w=0.48)],
               preset="day_ink"),
        ],
    })

    # ── P23: EPILOGUE & TACTICAL COAL (Light) ────────────────────────────────
    pages.append({
        "id": "p23_epilogue",
        "layout": "dialogue_4_story",
        "page_num": 23,
        "running_head": {"es": "EPÍLOGO // EL CARBÓN TÁCTICO", "en": "EPILOGUE // TACTICAL COAL"},
        "panels": [
            _p("p23_0", 1066.0, [0.14, 0.06, 0.78, 0.78],
               "peaceful sunny boulevard in The Glen with neon signage overhead",
               [_b("b23_0", "speech", [0.04, 0.08], "Un pequeño regalo: El Carbón Táctico. Ser bueno está sobrevalorado.",
                   "Plus a gift: Tactical Coal. Being strictly good is overrated.",
                   speaker="SANTA", show_tag=True, max_w=0.50)],
               preset="vista_wide"),
            _p("p23_1", 1076.0, [0.14, 0.06, 0.78, 0.78],
               "street corner plaza glowing warmly with reward confirmation",
               [_b("b23_1", "caption", [0.05, 0.08], "RECOMPENSAS: +4.000 €$ · CERTIFICADO · EL CARBÓN TÁCTICO (+28 TÉRMICO, +18 % CRÍTICO).",
                   "REWARDS: +€$4,000 · CERTIFICATE · TACTICAL COAL (+28 THERMAL, +18% CRIT).", max_w=0.86)]),
            _p("p23_2", 1120.5, [0.16, 0.06, 0.78, 0.79],
               "first-person close-up of mercenary slamming magazine into sleek black pistol",
               [_b("b23_2", "caption", [0.05, 0.08], "EL CARBÓN TÁCTICO · ARMA ICÓNICA.", "TACTICAL COAL · ICONIC PISTOL.", max_w=0.78)],
               preset="action_high"),
            _p("p23_3", 1125.0, [0.16, 0.06, 0.78, 0.79],
               "aiming sleek tactical pistol toward sunlit plaza horizon",
               [_b("b23_3", "caption", [0.04, 0.08], "Cada noche a medianoche, el quiosco cuatro sigue sirviendo café gratis. ¡Ho-ho-ho!",
                   "Every night at midnight, kiosk four still serves free coffee. Ho-ho-ho!", max_w=0.54)],
               preset="day_ink"),
        ],
    })

    # ── P24: BACK COVER (Dark) ───────────────────────────────────────────────
    pages.append({
        "id": "p24_back_cover",
        "layout": "back_cover",
        "dark_paper": True,
        "hide_page_num": True,
        "chrome": {
            "kind": "back_cover",
            "title": {"es": "S.A.N.T.A. v2.077", "en": "S.A.N.T.A. v2.077"},
            "issue_tag": {"es": "ARCHIVO #03 • 24 PÁGINAS", "en": "ARCHIVE #03 • 24 PAGES"},
            "blurb": {
                "es": "Un mod de comedia negra navideña bilingüe (ES/EN) para Cyberpunk 2077 (Juego Base 2.x, sin Phantom Liberty).\n\nIncluye NPC 3D propio de Nicolás Noel / S.A.N.T.A. v2.077, 96 líneas dobladas con lip-sync JALI, videollamada de doble capa, 4 villancicos instrumentales cyberpunk, 3 finales y la pistola icónica El Carbón Táctico.",
                "en": "A bilingual (EN/ES) holiday dark-comedy quest mod for Cyberpunk 2077 (Base Game 2.x, no Phantom Liberty required).\n\nFeatures custom 3D NPC Nicholas Noel / S.A.N.T.A. v2.077, 96 voiced lines with JALI lip-sync, dual-layer holocall, 4 original cyberpunk carols, 3 endings, and the iconic Tactical Coal pistol.",
            },
            "credits": {
                "es": "Portal central de mods, cómics, tráilers y noticias:\nhttps://videotutoriales.com/\n\nAutor: 0utKast · Licencia: Permisos 100 % Abiertos (Open Permissions).\nConstruido con Redscript, ArchiveXL, TweakXL, CET, Audioware y WolvenKit.",
                "en": "Central hub for mods, comics, trailers, and news:\nhttps://videotutoriales.com/\n\nAuthor: 0utKast · License: 100% Open Permissions.\nBuilt with Redscript, ArchiveXL, TweakXL, CET, Audioware & WolvenKit.",
            },
        },
        "panels": [
            _p("back_sky", 170.0, [0.14, 0.06, 0.78, 0.78],
               "sunset neon crosswalk in The Glen commercial district",
               [], preset="vista_wide", gamma=1.08),
        ],
    })

    return {
        "meta": {
            "title_es": "S.A.N.T.A. v2.077 — Cómic Completo",
            "title_en": "S.A.N.T.A. v2.077 — Full Comic",
            "author": "0utKast",
            "portal": "https://videotutoriales.com/",
        },
        "pages": pages,
    }


def main() -> None:
    sb = build_storyboard()
    OUT_JSON.write_text(json.dumps(sb, indent=2, ensure_ascii=False), encoding="utf-8")
    n_pages = len(sb["pages"])
    n_panels = sum(len(p["panels"]) for p in sb["pages"])
    char_counts = {}
    for p in sb["pages"]:
        for pan in p["panels"]:
            if pan.get("direct_sheet"):
                continue
            for c in pan.get("characters", []):
                char_counts[c] = char_counts.get(c, 0) + 1
    print(f"[STORYBOARD OK] {OUT_JSON} | pages={n_pages} | panels={n_panels} | audited_char_panels={char_counts}")


if __name__ == "__main__":
    main()
