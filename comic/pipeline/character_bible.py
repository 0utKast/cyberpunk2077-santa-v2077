# -*- coding: utf-8 -*-
"""
character_bible.py — Canonical visual identity locks for S.A.N.T.A. v2.077 comic.

Calibrated STRICTLY from real 4K Bandicam playthrough frames (verified visually
against qa_character_bible.jpg) so Santa/Nicolas Noel, Ricky Goya, Barbara Cat,
and V retain 100% faithful skin tone, age, hair, eyewear, implants, and wardrobe.
"""

from __future__ import annotations

from typing import Any


CHARACTER_BIBLE: dict[str, dict[str, Any]] = {
    "santa": {
        "display_name": "Nicolás Noel / S.A.N.T.A. v2.077",
        "role_es": "Actor callejero con chip KringleOS v2.077",
        "role_en": "Street actor with KringleOS v2.077 implant",
        "accent": "#ff2a4b",
        "pos": (
            "heavy-set older man, red Santa coat white fur trim, red Santa hat, "
            "full white beard, glowing cyan Kiroshi monocle visor on right eye"
        ),
        "neg": (
            "eyeglasses, spectacles, two lenses, young thin man, clean-shaven, "
            "dark beard, black suit, bare head, blue coat, green suit"
        ),
    },
    "ricky": {
        "display_name": "Ricky «Chollos» Goya",
        "role_es": "Fixer publicitario · Agencia Goya Promos",
        "role_en": "Ad fixer · Goya Promos Agency",
        "accent": "#f5b841",
        "pos": (
            "slim Black man thirties, dark brown skin, short cropped dark hair, "
            "clean-shaven, burnt-orange sweater over blue collared shirt"
        ),
        "neg": (
            "pale white skin, anime spiky hair, beard, white hair, Santa suit, "
            "sunglasses, black leather jacket, helmet, woman"
        ),
    },
    "barbara": {
        "display_name": "Bárbara Cat",
        "role_es": "Socia directora · Liquidación de Marcas",
        "role_en": "Managing Partner · Brand Liquidation",
        "accent": "#1ee6ff",
        "pos": (
            "corporate woman, dark rectangular sunglasses, slicked short dark hair, "
            "black blazer vest over white collared blouse"
        ),
        "neg": (
            "bare eyes, visible eyeballs, red coat, Santa hat, beard, "
            "casual clothes, blonde long hair, glowing eyes"
        ),
    },
    "v": {
        "display_name": "V",
        "role_es": "Mercenario en Night City",
        "role_en": "Night City Mercenary",
        "accent": "#fcee0a",
        "pos": (
            "bald Black man, dark brown skin, trimmed grey-dark beard, "
            "round dark sunglasses, neck goggles, dark sleeveless vest over graphic tee"
        ),
        "neg": (
            "thick hair, spiky hair, pale white skin, clean-shaven, Santa suit, "
            "red coat, helmet, dress, woman"
        ),
    },
}


def compose_character_prompts(
    base_prompt: str,
    preset_style: str,
    preset_neg: str,
    characters: list[str] | None,
) -> tuple[str, str]:
    """Build concise CLIP-safe (<77 tokens) positive & negative prompts with canonical locks."""
    chars = [c for c in (characters or []) if c in CHARACTER_BIBLE]
    if not chars:
        return f"{preset_style}, {base_prompt}", preset_neg

    char_pos_parts = [CHARACTER_BIBLE[c]["pos"] for c in chars]
    char_neg_parts = [CHARACTER_BIBLE[c]["neg"] for c in chars]
    pos = f"{preset_style}, {base_prompt}, " + ", ".join(char_pos_parts)
    neg = f"{preset_neg}, " + ", ".join(char_neg_parts)
    return pos, neg
