# -*- coding: utf-8 -*-
"""
build_santa_v2077_archive.py — Empaquetado autónomo de SantaV2077.archive + SantaV2077.xl
  1. Copia los 35 binarios verificados de Nicolás Noel (v0.9.13) desde dev_santa_cp2077/pack_stage
     hacia santa_v2077/pack_stage/dev_santa_cp2077/ (mod 100 % autónomo sin dependencias externas).
  2. Genera y compila vía WolvenKit.CLI (round-trip CR2W verificado):
       - santa_v2077\journal\santa_v2077.journal (misión compacta 4 actos + 5 pines GPS amarillos
         cocinados en Districts.Heywood + 3 shards en onscreens).
       - santa_v2077\localization\es-es.json
       - santa_v2077\localization\en-us.json
     (Incluye los 45 subtítulos ES/EN sincronizados desde santa_lines_data.py).
  3. Verifica 0 referencias a ep1\, empaqueta files/archive/pc/mod/SantaV2077.archive (38 entradas)
     y escribe files/archive/pc/mod/SantaV2077.xl.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = MOD_ROOT.parent.parent
sys.path.insert(0, str(MOD_ROOT / "tools"))
from santa_lines_data import SANTA_LINES  # noqa: E402

WK_CLI = WORKSPACE_ROOT / "tools" / "sdk" / "wolvenkit_cli" / "WolvenKit.CLI.exe"
SANTA_3D_STAGE = WORKSPACE_ROOT / "mods" / "dev_santa_cp2077" / "pack_stage" / "dev_santa_cp2077"
SRC_ACTORS_ARCHIVE = MOD_ROOT / "wolvenkit_src" / "archive"
PACK_STAGE = MOD_ROOT / "pack_stage"
TMP_JSON = MOD_ROOT / "tmp_json" / "archive_build"
OUT_MOD_DIR = MOD_ROOT / "files" / "archive" / "pc" / "mod"

# Coordenadas definitivas verificadas in-game (Heywood — The Glen)
POS_RICKY = (-1414.42, -764.33, 11.79)
POS_CLUE1_BURRITO = (-1410.74, -755.93, 11.85)
POS_CLUE2_TERMINAL = (-1416.80, -756.40, 11.79)
POS_CLUE3_GIFT = (-1418.20, -760.50, 11.79)
POS_NICOLAS = (-1529.58, -861.13, 7.68)
POS_ATM = (-1216.20, -826.00, 9.88)
POS_CONFESSION = (-1305.50, -828.00, 11.87)
POS_CAROL = (-1559.80, -917.50, 8.56)
POS_REPO = (-1666.80, -881.30, 8.58)
POS_BARBARA = (-1624.10, -816.40, 7.74)
POS_RELAY_CONSOLE = (-1625.98, -818.16, 7.74)

ANCHOR_NODEREF = "#q101_mp_to_elev_helper1"
ANCHOR_X = -1402.38293
ANCHOR_Y = 1289.48730
ANCHOR_Z = 119.97745


class HandleCounter:
    def __init__(self) -> None:
        self._v = 0

    def next(self) -> str:
        s = str(self._v)
        self._v += 1
        return s


def _loc_val(key: str) -> dict[str, str]:
    return {"unk1": "0", "value": key}


def _tdb_uint0() -> dict[str, str]:
    return {"$type": "TweakDBID", "$storage": "uint64", "$value": "0"}


def _tdb_str(val: str) -> dict[str, str]:
    return {"$type": "TweakDBID", "$storage": "string", "$value": val}


def _noderef0() -> dict[str, str]:
    return {"$type": "NodeRef", "$storage": "uint64", "$value": "0"}


def _cname_str(val: str) -> dict[str, str]:
    return {"$type": "CName", "$storage": "string", "$value": val}


def _assert_no_ep1(text: str, label: str) -> None:
    if re.search(r'(?:^|["\\/])ep1[\\/]', text, re.I):
        raise RuntimeError(f"Referencia ep1 prohibida en {label}")


def _run_wk(args: list[str]) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run([str(WK_CLI), *args], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"WolvenKit fallo ({proc.returncode}): {' '.join(args)}\n{proc.stdout}\n{proc.stderr}")
    return proc


def build_loc_dicts() -> tuple[dict[str, str], dict[str, str]]:
    es: dict[str, str] = {
        "santa_mod_title": "S.A.N.T.A. v2.077",
        "santa_quest_title": "S.A.N.T.A. v2.077",
        "santa_npc_nicolas_name": "Nicolás Noel / S.A.N.T.A. v2.077",
        "santa_npc_ricky_name": "Ricky «Chollos» Goya",
        "santa_npc_barbara_name": "Bárbara Cat",
        "santa_npc_guard_name": "Agente de Liquidación de Marca",
        "santa_npc_scav_name": "Carroñero Oportunista",
        "santa_npc_repo_name": "Agente de Embargo de Marca",
        "santa_spk_nicolas": "Nicolás Noel",
        "santa_spk_santa": "S.A.N.T.A. v2.077",
        "santa_spk_ricky": "Ricky «Chollos» Goya",
        "santa_spk_barbara": "Bárbara Cat",
        "santa_spk_vending": "Máquina de Burritos (KringleOS)",
        "santa_spk_pa": "Altavoz Corporativo",
        "santa_spk_v": "V",
        "santa_contact_ricky_name": "Ricky «Chollos» Goya",
        "santa_holo_header": "LÍNEA COMERCIAL // THE GLEN",

        # Interacciones mundo
        "santa_int_talk_ricky": "Hablar con Ricky «Chollos» Goya",
        "santa_int_clue1": "Inspeccionar máquina de burritos poseída",
        "santa_int_clue2": "Leer terminal «Lista de Niños Malos»",
        "santa_int_clue3": "Abrir paquete de «Regalo Motivacional»",
        "santa_int_talk_nicolas": "Hablar con Nicolás Noel (S.A.N.T.A.)",
        "santa_int_atm": "Revisar registro del «Cajero Filántropo»",
        "santa_int_conf_fuse": "Desactivar fusible del quiosco",
        "santa_int_conf_kiosk": "Purgar Quiosco de Confesiones",
        "santa_int_carol_beacon": "Apagar baliza de rastreo",
        "santa_int_carol_rep": "Silenciar Repetidor de Villancicos",
        "santa_int_repo_gift": "Recuperar paquete embargado",
        "santa_int_talk_barbara": "Hablar con Bárbara Cat",
        "santa_int_sabotage_node": "Desactivar nodo publicitario",
        "santa_int_console": "Usar consola del Relé Publicitario",
        "santa_hint_skip": "Saltar línea",

        # Objetivos y descripciones Journal (1 Objetivo = 1 Pin)
        "santa_obj_01_ricky": "Habla con Ricky «Chollos» Goya en la plaza comercial de The Glen.",
        "santa_desc_01_ricky": "Un agente publicitario desesperado pide ayuda: un actor con un chip navideño defectuoso de 2055 está regalando descuentos del 100 % en The Glen.",
        "santa_mp_01_ricky": "Ricky «Chollos» Goya",

        "santa_obj_02a_burrito": "Inspecciona la máquina de burritos hackeada en la plaza.",
        "santa_desc_02a_burrito": "Ricky dice que una máquina expendedora cercana lleva toda la mañana insultando clientes en tono festivo.",
        "santa_mp_02a_burrito": "Máquina de burritos hackeada",

        "santa_obj_02b_terminal": "Revisa el terminal de la «Lista de Niños Malos».",
        "santa_desc_02b_terminal": "La máquina mencionó un rastro en la plaza. Al lado hay un terminal público conectado al mismo chip.",
        "santa_mp_02b_terminal": "Terminal de la Lista",

        "santa_obj_02c_gift": "Abre el paquete de «Regalo Motivacional».",
        "santa_desc_02c_gift": "Solo queda inspeccionar la caja abandonada cerca de Ricky para encontrar la pista hacia Nicolás Noel.",
        "santa_mp_02c_gift": "Paquete motivacional",

        "santa_obj_02_clues": "Investiga los tres «milagros navideños» hackeados en la plaza.",
        "santa_desc_02_clues": "Sigue el rastro alrededor de las máquinas expendedoras: la máquina de burritos poseída, el terminal de la Lista de Niños Malos y el paquete motivacional.",
        "santa_mp_02_clues": "Máquina de burritos hackeada",

        "santa_obj_03_nicolas": "Encuentra y habla con Nicolás Noel en la plazoleta del suroeste.",
        "santa_desc_03_nicolas": "La voz censurada de la máquina te citó en una plazoleta cercana al suroeste de The Glen.",
        "santa_mp_03_nicolas": "Nicolás Noel (S.A.N.T.A.)",

        "santa_obj_03b_atm": "Detén el saqueo del «Cajero Filántropo» y revisa su registro.",
        "santa_desc_03b_atm": "Unos carroñeros intentan desvalijar un terminal hackeado por KringleOS que reparte medicinas gratis. Despeja la plaza y consulta el diagnóstico del chip.",
        "santa_mp_03b_atm": "Cajero Filántropo",

        "santa_obj_03b2_conf": "Desactiva los dos fusibles y purga el «Quiosco de Confesiones».",
        "santa_desc_03b2_conf": "KringleOS está pidiendo pecados corporativos a cambio de NiCola gratis. Sigue las indicaciones de Nicolás y S.A.N.T.A. para desenchufarlo sin combate.",
        "santa_mp_03b2_conf": "Quiosco de Confesiones",

        "santa_obj_03b3_carol": "Apaga las dos balizas y silencia el «Repetidor de Villancicos».",
        "santa_desc_03b3_carol": "El repetidor no deja de emitir villancicos corporativos de Militech. Desactiva las balizas de rastreo y apágalo siguiendo la guía de Nicolás.",
        "santa_mp_03b3_carol": "Repetidor de Villancicos",

        "santa_obj_03c_repo": "Recupera el último paquete de la «Lista de Niños Buenos».",
        "santa_desc_03c_repo": "Agentes de Embargo de Marca han interceptado un paquete escondido por Nicolás. Neutralízalos o burla la vigilancia para recuperar su contenido.",
        "santa_mp_03c_repo": "Paquete embargado",

        "santa_obj_04_relay": "Despeja a los agentes o desactiva los dos nodos del Patio del Relé.",
        "santa_desc_04_relay": "Bárbara Cat y tres agentes corporativos custodian el relé de KringleOS. Neutraliza la escolta o desactiva ambos nodos en sigilo para forzar un alto el fuego.",
        "santa_mp_04_relay": "Patio del Relé Publicitario",

        "santa_obj_04b_barbara": "Confronta cara a cara a Bárbara Cat.",
        "santa_desc_04b_barbara": "La seguridad del patio ha caído y Bárbara ha pedido alto el fuego. Habla con ella antes de acceder a la Consola del Relé.",
        "santa_mp_04b_barbara": "Bárbara Cat",

        "santa_obj_05_console": "Decide el destino de S.A.N.T.A. y Nicolás en la consola central.",
        "santa_desc_05_console": "La partición del relé está abierta: apaga el chip, libera a S.A.N.T.A. en un quiosco público o véndeselo a Bárbara Cat.",
        "santa_mp_05_console": "Consola del Relé",

        "santa_desc_done_a": "Desconectaste KringleOS de forma segura. Nicolás Noel recuperó su mente (y sus palabrotas), pero se quedó con la lista del barrio para ayudar por voluntad propia. Ricky pagó tus 8.000 edies.",
        "santa_desc_done_b": "Separaste la partición: Nicolás es libre y S.A.N.T.A. v2.077 vive ahora en el quiosco cuatro repartiendo cada noche café y medicinas gratis a quien tenga saldo cero. Te regaló «El Carbón Táctico».",
        "santa_desc_done_c": "Vendiste los derechos a Bárbara Cat por 12.000 edies. S.A.N.T.A. anuncia rifles Militech… pero escondió una copia de su lista buena en tres cafeteras de Heywood.",

        # Opciones de diálogo (Hubs 1, 2, 3)
        "santa_dlg_h1_q1": "¿Un ciberpsicópata vestido de Papá Noel?",
        "santa_dlg_h1_q2": "¿Qué agencia contrata a un Papá Noel en Night City?",
        "santa_dlg_h1_go": "¿Cuánto pagas y dónde lo encuentro?",

        "santa_dlg_h2_q1": "¿Así que sois dos personas en la misma cabeza?",
        "santa_dlg_h2_q2": "¿Por qué llevas un monóculo Kiroshi con un LED rojo?",
        "santa_dlg_h2_go": "Ricky Goya me paga para desconectarte. ¿Cómo te quito ese chip?",

        "santa_dlg_h3_end_a": "[Borrar a S.A.N.T.A. y liberar a Nicolás (8.000 €$)]",
        "santa_dlg_h3_end_b": "[Separarlos: liberar a Nicolás y mudar a S.A.N.T.A. al quiosco cuatro]",
        "santa_dlg_h3_end_c": "[Vender el chip a Bárbara Cat (12.000 €$)]",

        "santa_dlg_h4_q1": "¿En serio vas a borrar a un actor por regalar un inhalador?",
        "santa_dlg_h4_q2": "Ricky Goya cree que solo buscas evitar una demanda de Kiroshi.",
        "santa_dlg_h4_go": "Se acabó el discurso legal. Apártate de la consola.",

        # Avisos HUD breves
        "santa_hud_clue_1": "Pista 1/3: Máquina de burritos revisada.",
        "santa_hud_clue_2": "Pista 2/3: Shard «Lista de Niños Malos» recogido.",
        "santa_hud_clue_3": "Pista 3/3: Shard «Factura en Do Mayor» recogido.",
        "santa_hud_atm_done": "Registro del Cajero Filántropo recuperado.",
        "santa_hud_conf_fuse1": "Fusible 1/2 desactivado.",
        "santa_hud_conf_fuse2": "Fusible 2/2 desactivado: ya puedes purgar el quiosco.",
        "santa_hud_conf_done": "Quiosco de Confesiones purgado.",
        "santa_hud_carol_b1": "Baliza 1/2 apagada.",
        "santa_hud_carol_b2": "Baliza 2/2 apagada: ya puedes silenciar el repetidor.",
        "santa_hud_carol_done": "Repetidor silenciado. Shard «Manual de Supervivencia» recogido.",
        "santa_hud_repo_done": "Shard «Orden de Liquidación Total» recogido.",
        "santa_hud_clear_first": "Neutraliza a los enemigos primero.",
        "santa_hud_barbara_ready": "Alto el fuego: confronta a Bárbara Cat.",
        "santa_hud_node_off": "Nodo publicitario desactivado.",
        "santa_hud_console_open": "Consola del Relé desbloqueada.",
        "santa_hud_paid_a": "Recibidos 8.000 €$. Final A: Desenchufar el Milagro.",
        "santa_hud_paid_b": "Recibidos 4.000 €$, Certificado y El Carbón Táctico. Final B: Espíritu Libre.",
        "santa_hud_paid_c": "Recibidos 12.000 €$. Final C: Liquidación de Activos.",

        # Ficha visual de recompensas (HUD + Shard permanente)
        "santa_rew_title": "RECOMPENSAS — S.A.N.T.A. v2.077",
        "santa_rew_a_body": (
            "FINAL A: DESENCHUFAR EL MILAGRO\n"
            "• +8.000 €$ transferidos por Ricky Goya\n"
            "• Nicolás Noel recupera su mente libre\n"
            "• Shard permanente: Resumen de Recompensas\n"
            "  (Consulta tu Diario -> Fragmentos)"
        ),
        "santa_rew_b_body": (
            "FINAL B: ESPÍRITU LIBRE\n"
            "• +4.000 €$ | Nicolás libre y S.A.N.T.A. vivo\n"
            "• Pistola icónica: EL CARBÓN TÁCTICO\n"
            "  (+28 Daño Térmico | +18% Prob. Crítico | -15% Recarga)\n"
            "• Shard: Certificado de Niño Moderadamente Bueno"
        ),
        "santa_rew_c_body": (
            "FINAL C: LIQUIDACIÓN DE ACTIVOS\n"
            "• +12.000 €$ transferidos por Bárbara Cat\n"
            "• El chip pasa a la firma (copia oculta en Heywood)\n"
            "• Shard permanente: Resumen de Recompensas\n"
            "  (Consulta tu Diario -> Fragmentos)"
        ),
        "santa_rew_footer": "Guardado en Diario -> Fragmentos",

        # Shards e Ítem Icónico
        "santa_shard_survival_name": "Manual de Supervivencia Festiva v2.077",
        "santa_shard_survival_desc": (
            "1. Si un cable dice «azul» en Night City, es rojo.\n"
            "2. Ante una auditoría de Militech, sonríe y ofrece un burrito tibio.\n"
            "3. Nunca pulses el botón de villancicos dos veces seguidas."
        ),
        "santa_shard_rewards_name": "Ficha de Recompensas — Caso Noel",
        "santa_shard_rewards_desc": (
            "RESUMEN DE RECOMPENSAS DE S.A.N.T.A. v2.077 (v1.1.0):\n"
            "• Final A (Borrar chip): +8.000 €$, Nicolás libre y subfusil icónico «Bastón de Caramelo».\n"
            "• Final B (Separar chip): +4.000 €$, Certificado Oficial y EL ARSENAL NAVIDEÑO COMPLETO "
            "(«El Carbón Táctico», «Bastón de Caramelo» y «Árbol de Navidad-2077»).\n"
            "• Final C (Vender a Bárbara): +12.000 €$ y ametralladora icónica «Árbol de Navidad-2077»."
        ),
        "santa_shard_liq_name": "Orden de Liquidación Total — Caso Noel",
        "santa_shard_liq_desc": (
            "DEPARTAMENTO DE LIQUIDACIÓN DE MARCA — CONFIDENCIAL\n"
            "Motivo: Distribución no autorizada de inhaladores, cafés y condonación de deudas médicas.\n"
            "Riesgo comercial: Precedente contagioso en el distrito de Heywood.\n"
            "Resolución: Borrado neural inmediato del activo y requisa del chip KringleOS v2.077.\n"
            "Firmado: Bárbara Cat, Socia Directora."
        ),
        "santa_shard_naughty_name": "Lista de Niños Malos de Night City 2077",
        "santa_shard_naughty_desc": (
            "Generado automáticamente por KringleOS v2.077 (sin supervisión legal):\n"
            "1. Adam Smasher — Falta grave de empatía y exceso de plomo bajo el árbol.\n"
            "2. Yorinobu Arasaka — Discusión familiar fuera de calendario.\n"
            "3. Agente de Trauma Team #441 — Facturó suplemento por oxígeno en Nochebuena.\n"
            "4. El conductor del Villefort en doble fila — Bloquea trineos y burritos.\n"
            "5. Ricky «Chollos» Goya — Contrato temporal sin cobertura de salud mental."
        ),
        "santa_shard_rent_name": "Factura de Alquiler en Do Mayor",
        "santa_shard_rent_desc": (
            "Noche de paz, noche de deuda… tu alquiler vence el día dos. "
            "Si abonas hoy sin retraso, solo te cortamos el agua caliente una vez. — Firma: FelizSoft."
        ),
        "santa_shard_cert_name": "Certificado Oficial de Niño Moderadamente Bueno",
        "santa_shard_cert_desc": (
            "Certificamos que V solo ha cometido las infracciones estrictamente necesarias para sobrevivir en Night City. "
            "Válido por un burrito tibio y una sonrisa sin anuncios."
        ),
        "santa_item_coal_name": "El Carbón Táctico",
        "santa_item_coal_desc": "Pistola icónica negro carbón mate con brasas rojas incandescentes. Bonificaciones: +28 Daño Térmico, +18% Probabilidad Crítica, -15% tiempo de recarga.",
        "santa_item_candycane_name": "Bastón de Caramelo",
        "santa_item_candycane_desc": "Subfusil icónico Saratoga pintado a rayas rojo carmesí y blanco caramelo con remates dorados. Efecto «Menta Explosiva»: +24 Daño Térmico, +20% Probabilidad Crítica, +15% cadencia de tiro.",
        "santa_item_treelmg_name": "Árbol de Navidad-2077",
        "santa_item_treelmg_desc": "Ametralladora ligera icónica Defender en verde pino metálico con adornos dorados y luces festivas emisivas. Efecto «Ráfaga Festiva»: +22 Daño Térmico, +18 Daño Eléctrico, +30 balas en cargador y -20% retroceso.",
    }

    en: dict[str, str] = {
        "santa_mod_title": "S.A.N.T.A. v2.077",
        "santa_quest_title": "S.A.N.T.A. v2.077",
        "santa_npc_nicolas_name": "Nicholas Noel / S.A.N.T.A. v2.077",
        "santa_npc_ricky_name": "Ricky \"Bargains\" Goya",
        "santa_npc_barbara_name": "Barbara Cat",
        "santa_npc_guard_name": "Brand Liquidation Agent",
        "santa_npc_scav_name": "Opportunistic Scav",
        "santa_npc_repo_name": "Brand Repo Agent",
        "santa_spk_nicolas": "Nicholas Noel",
        "santa_spk_santa": "S.A.N.T.A. v2.077",
        "santa_spk_ricky": "Ricky \"Bargains\" Goya",
        "santa_spk_barbara": "Barbara Cat",
        "santa_spk_vending": "Burrito Vending Machine (KringleOS)",
        "santa_spk_pa": "Corporate Loudspeaker",
        "santa_spk_v": "V",
        "santa_contact_ricky_name": "Ricky \"Bargains\" Goya",
        "santa_holo_header": "AD LINE // THE GLEN",

        "santa_int_talk_ricky": "Talk to Ricky \"Bargains\" Goya",
        "santa_int_clue1": "Inspect possessed burrito machine",
        "santa_int_clue2": "Read \"Naughty List\" terminal",
        "santa_int_clue3": "Open \"Motivational Gift\" parcel",
        "santa_int_talk_nicolas": "Talk to Nicholas Noel (S.A.N.T.A.)",
        "santa_int_atm": "Inspect \"Philanthropist ATM\" log",
        "santa_int_conf_fuse": "Disable kiosk fuse",
        "santa_int_conf_kiosk": "Purge Confession Kiosk",
        "santa_int_carol_beacon": "Shut down tracking beacon",
        "santa_int_carol_rep": "Silence Carol Repeater",
        "santa_int_repo_gift": "Recover seized parcel",
        "santa_int_talk_barbara": "Talk to Barbara Cat",
        "santa_int_sabotage_node": "Disable ad relay node",
        "santa_int_console": "Use Ad Relay Console",
        "santa_hint_skip": "Skip line",

        "santa_obj_01_ricky": "Talk to Ricky \"Bargains\" Goya in The Glen commercial plaza.",
        "santa_desc_01_ricky": "A panicked ad agent needs help: an actor slotted with a busted 2055 holiday chip is handing out unauthorized 100% discounts in The Glen.",
        "santa_mp_01_ricky": "Ricky \"Bargains\" Goya",

        "santa_obj_02a_burrito": "Inspect the hacked burrito machine in the plaza.",
        "santa_desc_02a_burrito": "Ricky says a nearby vending machine has been insulting customers in a jolly tone all morning.",
        "santa_mp_02a_burrito": "Hacked burrito machine",

        "santa_obj_02b_terminal": "Check the \"Naughty List\" terminal.",
        "santa_desc_02b_terminal": "The machine left a trail in the plaza. A public terminal nearby is linked to the same chip.",
        "santa_mp_02b_terminal": "Naughty List terminal",

        "santa_obj_02c_gift": "Open the \"Motivational Gift\" parcel.",
        "santa_desc_02c_gift": "Just one abandoned case left near Ricky to trace Nicholas Noel.",
        "santa_mp_02c_gift": "Motivational parcel",

        "santa_obj_02_clues": "Investigate the three hacked \"holiday miracles\" in the plaza.",
        "santa_desc_02_clues": "Follow the trail around the vending machines: the possessed burrito machine, the Naughty List terminal, and the motivational parcel.",
        "santa_mp_02_clues": "Hacked burrito machine",

        "santa_obj_03_nicolas": "Find and talk to Nicholas Noel in the southwest plaza.",
        "santa_desc_03_nicolas": "The censored voice from the machine pointed you to a nearby plaza southwest in The Glen.",
        "santa_mp_03_nicolas": "Nicholas Noel (S.A.N.T.A.)",

        "santa_obj_03b_atm": "Stop the scavs looting the \"Philanthropist ATM\" and check its log.",
        "santa_desc_03b_atm": "Scavs are prying open a terminal hacked by KringleOS to hand out free meds. Clear the plaza and inspect the chip's diagnostic log.",
        "santa_mp_03b_atm": "Philanthropist ATM",

        "santa_obj_03b2_conf": "Disable both fuses and purge the \"Confession Kiosk\".",
        "santa_desc_03b2_conf": "KringleOS is demanding corporate confessions in exchange for free NiCola. Follow Nicholas and S.A.N.T.A.'s directions to unplug it without a shootout.",
        "santa_mp_03b2_conf": "Confession Kiosk",

        "santa_obj_03b3_carol": "Shut down both beacons and silence the \"Carol Repeater\".",
        "santa_desc_03b3_carol": "The repeater won't stop blasting Militech holiday jingles. Disable the tracking beacons and shut it down with Nicholas's guidance.",
        "santa_mp_03b3_carol": "Carol Repeater",

        "santa_obj_03c_repo": "Recover the last parcel from the \"Nice List\".",
        "santa_desc_03c_repo": "Brand Repo Agents intercepted a gift Nicholas hid for a local kid. Neutralize them or slip past to recover its contents.",
        "santa_mp_03c_repo": "Seized parcel",

        "santa_obj_04_relay": "Clear the agents or disable both nodes in the Ad Relay courtyard.",
        "santa_desc_04_relay": "Barbara Cat and three corporate agents guard the relay trapping KringleOS. Neutralize the escort or disable both nodes silently to force a ceasefire.",
        "santa_mp_04_relay": "Ad Relay Courtyard",

        "santa_obj_04b_barbara": "Confront Barbara Cat face-to-face.",
        "santa_desc_04b_barbara": "Security is down and Barbara called a ceasefire. Talk to her before accessing the Relay Console.",
        "santa_mp_04b_barbara": "Barbara Cat",

        "santa_obj_05_console": "Decide the fate of S.A.N.T.A. and Nicholas at the central console.",
        "santa_desc_05_console": "The relay partition is open: wipe the chip, free S.A.N.T.A. into a public kiosk, or sell the rights to Barbara Cat.",
        "santa_mp_05_console": "Relay Console",

        "santa_desc_done_a": "You safely wiped KringleOS. Nicholas Noel got his mind (and swears) back—and kept the neighborhood list to help out on his own. Ricky paid your 8,000 eddies.",
        "santa_desc_done_b": "You split the partition: Nicholas is free and S.A.N.T.A. v2.077 now lives in kiosk four dropping free coffee and meds every night for anyone at zero balance. He gifted you Tactical Coal.",
        "santa_desc_done_c": "You sold KringleOS's rights to Barbara Cat for 12,000 eddies. S.A.N.T.A. announces Militech rifles… yet hid a backup of his nice list in three Heywood coffee machines.",

        "santa_dlg_h1_q1": "A cyberpsycho dressed as Santa?",
        "santa_dlg_h1_q2": "What kind of agency hires a Santa in Night City?",
        "santa_dlg_h1_go": "How much are you paying and where do I find him?",

        "santa_dlg_h2_q1": "So you're two people sharing one skull?",
        "santa_dlg_h2_q2": "Why are you wearing a Kiroshi monocle with a red LED?",
        "santa_dlg_h2_go": "Ricky Goya's paying me to unplug you. How do I pull that chip?",

        "santa_dlg_h3_end_a": "[Wipe S.A.N.T.A. and free Nicholas (€$8,000)]",
        "santa_dlg_h3_end_b": "[Split them: free Nicholas and move S.A.N.T.A. to kiosk four]",
        "santa_dlg_h3_end_c": "[Sell the chip to Barbara Cat (€$12,000)]",

        "santa_dlg_h4_q1": "Are you seriously erasing an actor over a free inhaler?",
        "santa_dlg_h4_q2": "Ricky Goya thinks you're just dodging a Kiroshi lawsuit.",
        "santa_dlg_h4_go": "Enough legal talk. Step away from the console.",

        "santa_hud_clue_1": "Clue 1/3: Burrito machine inspected.",
        "santa_hud_clue_2": "Clue 2/3: \"Naughty List\" shard collected.",
        "santa_hud_clue_3": "Clue 3/3: \"Rent Invoice in C Major\" shard collected.",
        "santa_hud_atm_done": "Philanthropist ATM diagnostic log recovered.",
        "santa_hud_conf_fuse1": "Fuse 1/2 disabled.",
        "santa_hud_conf_fuse2": "Fuse 2/2 disabled: main kiosk ready to purge.",
        "santa_hud_conf_done": "Confession Kiosk purged.",
        "santa_hud_carol_b1": "Beacon 1/2 shut down.",
        "santa_hud_carol_b2": "Beacon 2/2 shut down: main repeater ready to silence.",
        "santa_hud_carol_done": "Repeater silenced. \"Survival Manual\" shard collected.",
        "santa_hud_repo_done": "\"Full Liquidation Order\" shard collected.",
        "santa_hud_clear_first": "Neutralize the hostiles first.",
        "santa_hud_barbara_ready": "Ceasefire called: confront Barbara Cat.",
        "santa_hud_node_off": "Ad relay node disabled.",
        "santa_hud_console_open": "Relay Console unlocked.",
        "santa_hud_paid_a": "Received €$8,000. Ending A: Unplug the Miracle.",
        "santa_hud_paid_b": "Received €$4,000, Certificate, and Tactical Coal. Ending B: Free Spirit.",
        "santa_hud_paid_c": "Received €$12,000. Ending C: Asset Liquidation.",

        "santa_rew_title": "REWARDS — S.A.N.T.A. v2.077",
        "santa_rew_a_body": (
            "ENDING A: UNPLUG THE MIRACLE\n"
            "• +€$8,000 wired by Ricky Goya\n"
            "• Nicholas Noel recovers his free mind\n"
            "• Permanent shard: Reward Summary\n"
            "  (Check Journal -> Shards)"
        ),
        "santa_rew_b_body": (
            "ENDING B: FREE SPIRIT\n"
            "• +€$4,000 | Nicholas free & S.A.N.T.A. alive\n"
            "• Iconic pistol: TACTICAL COAL\n"
            "  (+28 Thermal Dmg | +18% Crit Chance | -15% Reload)\n"
            "• Shard: Moderately Nice Kid Certificate"
        ),
        "santa_rew_c_body": (
            "ENDING C: ASSET LIQUIDATION\n"
            "• +€$12,000 wired by Barbara Cat\n"
            "• Chip transferred (hidden backup in Heywood)\n"
            "• Permanent shard: Reward Summary\n"
            "  (Check Journal -> Shards)"
        ),
        "santa_rew_footer": "Saved to Journal -> Shards",

        "santa_shard_survival_name": "Festive Survival Manual v2.077",
        "santa_shard_survival_desc": (
            "1. If a wire says \"blue\" in Night City, it's red.\n"
            "2. During a Militech audit, smile and offer a lukewarm burrito.\n"
            "3. Never press the carol button twice in a row."
        ),
        "santa_shard_rewards_name": "Reward Summary — Noel Case",
        "santa_shard_rewards_desc": (
            "S.A.N.T.A. v2.077 REWARD SUMMARY (v1.1.0):\n"
            "• Ending A (Wipe chip): +€$8,000, Nicholas freed, and iconic SMG \"Candy Cane\".\n"
            "• Ending B (Split chip): +€$4,000, Official Certificate, and the FULL HOLIDAY ARSENAL "
            "(\"Tactical Coal\", \"Candy Cane\", and \"Tannenbaum-2077\").\n"
            "• Ending C (Sell to Barbara): +€$12,000 and iconic LMG \"Tannenbaum-2077\"."
        ),

        "santa_shard_liq_name": "Full Liquidation Order — Noel Case",
        "santa_shard_liq_desc": (
            "BRAND LIQUIDATION DEPARTMENT — CONFIDENTIAL\n"
            "Violation: Unauthorized distribution of inhalers, coffee, and wiped medical bills.\n"
            "Commercial risk: Contagious precedent across Heywood.\n"
            "Resolution: Immediate neural wipe of asset and confiscation of KringleOS v2.077.\n"
            "Signed: Barbara Cat, Managing Partner."
        ),

        "santa_shard_naughty_name": "Night City Naughty List 2077",
        "santa_shard_naughty_desc": (
            "Auto-generated by KringleOS v2.077 (no legal review):\n"
            "1. Adam Smasher — Severe lack of empathy and excessive lead under the tree.\n"
            "2. Yorinobu Arasaka — Off-schedule family argument.\n"
            "3. Trauma Team Agent #441 — Charged an oxygen surcharge on Christmas Eve.\n"
            "4. Double-parked Villefort driver — Blocking both sleighs and burrito deliveries.\n"
            "5. Ricky \"Bargains\" Goya — Temp contract with zero mental health coverage."
        ),
        "santa_shard_rent_name": "Rent Invoice in C Major",
        "santa_shard_rent_desc": (
            "Silent night, overdue night… your rent is due on the second. "
            "Pay today without delay and we'll only cut your hot water once. — Signed: HappySoft."
        ),
        "santa_shard_cert_name": "Official Moderately Nice Kid Certificate",
        "santa_shard_cert_desc": (
            "This certifies that V committed only the felonies strictly necessary to survive Night City. "
            "Good for one lukewarm burrito and an ad-free smile."
        ),
        "santa_item_coal_name": "Tactical Coal",
        "santa_item_coal_desc": "Iconic matte-charcoal pistol with glowing ember-red sights and trim. Bonuses: +28 Thermal Damage, +18% Crit Chance, -15% reload time.",
        "santa_item_candycane_name": "Candy Cane",
        "santa_item_candycane_desc": "Iconic striped crimson-and-white Militech Saratoga SMG with gold trim. Peppermint Burn: +24 Thermal Damage, +20% Crit Chance, +15% fire rate.",
        "santa_item_treelmg_name": "Tannenbaum-2077",
        "santa_item_treelmg_desc": "Iconic pine-green Constitutional Defender LMG with gold and crimson holiday trim plus glowing festive lights. Festive Barrage: +22 Thermal Damage, +18 Electric Damage, +30 mag capacity, -20% recoil.",
    }

    for row in SANTA_LINES:
        lid = str(row["id"])
        es[lid] = str(row["es_sub"])
        en[lid] = str(row["en_sub"])
    return es, en


def build_journal_json() -> dict[str, Any]:
    hc = HandleCounter()
    root_h = hc.next()
    quests_h = hc.next()
    folder_h = hc.next()
    quest_h = hc.next()
    phase_h = hc.next()

    def make_node(tname: str, **kwargs: Any) -> dict[str, Any]:
        h = hc.next()
        d: dict[str, Any] = {"$type": tname}
        d.update(kwargs)
        return {"HandleId": h, "Data": d}

    def make_pin(pin_id: str, cap_key: str, pos: tuple[float, float, float]) -> dict[str, Any]:
        x, y, z = pos
        return make_node(
            "gameJournalQuestMapPin",
            enableGPS=1,
            entries=[],
            id=pin_id,
            journalEntryOverrideDataList=[],
            mappinData={
                "$type": "gamemappinsMappinData",
                "active": 1,
                "debugCaption": "",
                "localizedCaption": _loc_val(cap_key),
                "mappinType": _tdb_str("Mappins.SantaV2077QuestMappin"),
                "scriptData": None,
                "variant": "ExclamationMarkVariant",
                "visibleThroughWalls": 1,
            },
            offset={
                "$type": "Vector3",
                "X": round(x - ANCHOR_X, 3),
                "Y": round(y - ANCHOR_Y, 3),
                "Z": round(z - ANCHOR_Z + 1.15, 3),
            },
            reference={
                "$type": "gameEntityReference",
                "dynamicEntityUniqueName": _cname_str("None"),
                "names": [],
                "reference": {"$type": "NodeRef", "$storage": "string", "$value": ANCHOR_NODEREF},
                "sceneActorContextName": _cname_str("None"),
                "slotName": _cname_str("None"),
                "type": "EntityRef",
            },
            slotName=_cname_str("None"),
            uiAnimation=_tdb_uint0(),
        )

    def make_obj(oid: str, obj_key: str, desc_id: str, desc_key: str, pin_id: str, pin_key: str, pos: tuple[float, float, float]) -> dict[str, Any]:
        desc = make_node("gameJournalQuestDescription", description=_loc_val(desc_key), id=desc_id, journalEntryOverrideDataList=[])
        pin = make_pin(pin_id, pin_key, pos)
        return make_node(
            "gameJournalQuestObjective",
            counter=0,
            description=_loc_val(obj_key),
            districtID="Districts.Heywood",
            entries=[desc, pin],
            id=oid,
            itemID=_tdb_uint0(),
            journalEntryOverrideDataList=[],
            locationPrefabRef=_noderef0(),
            optional=0,
        )

    objs = [
        make_obj("obj_01_ricky", "santa_obj_01_ricky", "desc_01_ricky", "santa_desc_01_ricky", "mp_01_ricky", "santa_mp_01_ricky", POS_RICKY),
        make_obj("obj_02a_burrito", "santa_obj_02a_burrito", "desc_02a_burrito", "santa_desc_02a_burrito", "mp_02a_burrito", "santa_mp_02a_burrito", POS_CLUE1_BURRITO),
        make_obj("obj_02b_terminal", "santa_obj_02b_terminal", "desc_02b_terminal", "santa_desc_02b_terminal", "mp_02b_terminal", "santa_mp_02b_terminal", POS_CLUE2_TERMINAL),
        make_obj("obj_02c_gift", "santa_obj_02c_gift", "desc_02c_gift", "santa_desc_02c_gift", "mp_02c_gift", "santa_mp_02c_gift", POS_CLUE3_GIFT),
        make_obj("obj_03_nicolas", "santa_obj_03_nicolas", "desc_03_nicolas", "santa_desc_03_nicolas", "mp_03_nicolas", "santa_mp_03_nicolas", POS_NICOLAS),
        make_obj("obj_03b_atm", "santa_obj_03b_atm", "desc_03b_atm", "santa_desc_03b_atm", "mp_03b_atm", "santa_mp_03b_atm", POS_ATM),
        make_obj("obj_03b2_conf", "santa_obj_03b2_conf", "desc_03b2_conf", "santa_desc_03b2_conf", "mp_03b2_conf", "santa_mp_03b2_conf", POS_CONFESSION),
        make_obj("obj_03b3_carol", "santa_obj_03b3_carol", "desc_03b3_carol", "santa_desc_03b3_carol", "mp_03b3_carol", "santa_mp_03b3_carol", POS_CAROL),
        make_obj("obj_03c_repo", "santa_obj_03c_repo", "desc_03c_repo", "santa_desc_03c_repo", "mp_03c_repo", "santa_mp_03c_repo", POS_REPO),
        make_obj("obj_04_relay", "santa_obj_04_relay", "desc_04_relay", "santa_desc_04_relay", "mp_04_relay", "santa_mp_04_relay", POS_RELAY_CONSOLE),
        make_obj("obj_04b_barbara", "santa_obj_04b_barbara", "desc_04b_barbara", "santa_desc_04b_barbara", "mp_04b_barbara", "santa_mp_04b_barbara", POS_BARBARA),
        make_obj("obj_05_console", "santa_obj_05_console", "desc_05_console", "santa_desc_05_console", "mp_05_console", "santa_mp_05_console", POS_RELAY_CONSOLE),
    ]
    done_a = make_node("gameJournalQuestDescription", description=_loc_val("santa_desc_done_a"), id="desc_done_a", journalEntryOverrideDataList=[])
    done_b = make_node("gameJournalQuestDescription", description=_loc_val("santa_desc_done_b"), id="desc_done_b", journalEntryOverrideDataList=[])
    done_c = make_node("gameJournalQuestDescription", description=_loc_val("santa_desc_done_c"), id="desc_done_c", journalEntryOverrideDataList=[])

    phase_node = {
        "HandleId": phase_h,
        "Data": {
            "$type": "gameJournalQuestPhase",
            "id": "phase_main",
            "journalEntryOverrideDataList": [],
            "locationPrefabRef": _noderef0(),
            "entries": [*objs, done_a, done_b, done_c],
        },
    }
    quest_node = {
        "HandleId": quest_h,
        "Data": {
            "$type": "gameJournalQuest",
            "districtID": "Districts.Heywood",
            "entries": [phase_node],
            "id": "santa_main",
            "journalEntryOverrideDataList": [],
            "recommendedLevelID": _tdb_uint0(),
            "title": _loc_val("santa_quest_title"),
            "type": "SideQuest",
        },
    }
    quests_folder = {
        "HandleId": quests_h,
        "Data": {
            "$type": "gameJournalPrimaryFolderEntry",
            "id": "quests",
            "journalEntryOverrideDataList": [],
            "entries": [
                {
                    "HandleId": folder_h,
                    "Data": {
                        "$type": "gameJournalFolderEntry",
                        "entries": [quest_node],
                        "id": "santa_v2077",
                        "journalEntryOverrideDataList": [],
                    },
                }
            ],
        },
    }

    onscreens_h = hc.next()
    grp_h = hc.next()
    shards = [
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_naughty_desc"), iconID=_tdb_uint0(), id="santa_shard_naughty", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_naughty_name")),
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_rent_desc"), iconID=_tdb_uint0(), id="santa_shard_rent", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_rent_name")),
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_cert_desc"), iconID=_tdb_uint0(), id="santa_shard_cert", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_cert_name")),
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_liq_desc"), iconID=_tdb_uint0(), id="santa_shard_liq", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_liq_name")),
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_survival_desc"), iconID=_tdb_uint0(), id="santa_shard_survival", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_survival_name")),
        make_node("gameJournalOnscreen", description=_loc_val("santa_shard_rewards_desc"), iconID=_tdb_uint0(), id="santa_shard_rewards", journalEntryOverrideDataList=[], tag=_cname_str("quests"), title=_loc_val("santa_shard_rewards_name")),
    ]
    onscreens_folder = {
        "HandleId": onscreens_h,
        "Data": {
            "$type": "gameJournalPrimaryFolderEntry",
            "id": "onscreens",
            "journalEntryOverrideDataList": [],
            "entries": [
                {
                    "HandleId": grp_h,
                    "Data": {
                        "$type": "gameJournalOnscreenGroup",
                        "id": "santa_v2077_shards",
                        "journalEntryOverrideDataList": [],
                        "entries": shards,
                    },
                }
            ],
        },
    }

    contacts_h = hc.next()
    contact_ricky = make_node(
        "gameJournalContact",
        avatarID=_tdb_str("PhoneAvatars.Avatar_Viktor"),
        entries=[],
        id="ricky_goya",
        isCallableDefault=0,
        journalEntryOverrideDataList=[],
        name=_loc_val("santa_contact_ricky_name"),
        type="Caller",
        useFlatMessageLayout=1,
    )
    contacts_folder = {
        "HandleId": contacts_h,
        "Data": {
            "$type": "gameJournalPrimaryFolderEntry",
            "id": "contacts",
            "journalEntryOverrideDataList": [],
            "entries": [contact_ricky],
        },
    }

    return {
        "Header": {
            "WolvenKitVersion": "9.1.1",
            "WKitJsonVersion": "0.0.9",
            "GameVersion": 2310,
            "ExportedDateTime": "2026-12-19T15:20:00.0000000Z",
            "DataType": "CR2W",
            "ArchiveFileName": "santa_v2077\\journal\\santa_v2077.journal",
        },
        "Data": {
            "Version": 195,
            "BuildVersion": 0,
            "RootChunk": {
                "$type": "gameJournalResource",
                "cookingPlatform": "PLATFORM_PC",
                "entry": {
                    "HandleId": root_h,
                    "Data": {
                        "$type": "gameJournalRootFolderEntry",
                        "descriptor": {
                            "DepotPath": {"$type": "ResourcePath", "$storage": "string", "$value": "base\\journal\\descriptor.journaldesc"},
                            "Flags": "Soft",
                        },
                        "entries": [quests_folder, onscreens_folder, contacts_folder],
                    },
                },
            },
        },
    }


def make_loc_json(depot_path: str, mapping: dict[str, str]) -> dict[str, Any]:
    entries = [
        {
            "$type": "localizationPersistenceOnScreenEntry",
            "femaleVariant": val,
            "maleVariant": "",
            "primaryKey": "0",
            "secondaryKey": key,
        }
        for key, val in mapping.items()
    ]
    return {
        "Header": {
            "WolvenKitVersion": "9.1.1",
            "WKitJsonVersion": "0.0.9",
            "GameVersion": 2310,
            "ExportedDateTime": "2026-12-19T15:20:00.0000000Z",
            "DataType": "CR2W",
            "ArchiveFileName": depot_path,
        },
        "Data": {
            "Version": 195,
            "BuildVersion": 0,
            "RootChunk": {
                "$type": "JsonResource",
                "cookingPlatform": "PLATFORM_PC",
                "root": {
                    "HandleId": "0",
                    "Data": {
                        "$type": "localizationPersistenceOnScreenEntries",
                        "entries": entries,
                    },
                },
            },
        },
    }


def build_static_gift_case_ent() -> Path:
    """Clona heigui_dead_drop_case.ent.json (maletín militar estático limpio, meshAppearance=default, sin loot vanilla)."""
    donor_json = WORKSPACE_ROOT / "mods" / "hei_gui_stealth" / "wolvenkit_src" / "archive" / "hei_gui_stealth" / "entities" / "heigui_dead_drop_case.ent.json"
    assert donor_json.is_file(), f"Falta plantilla limpia: {donor_json}"
    out_dir = SRC_ACTORS_ARCHIVE / "santa_v2077" / "entities"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_ent = out_dir / "santa_prop_gift.ent"
    tmp_dir = TMP_JSON / "gift_prop"
    rt_dir = TMP_JSON / "gift_prop_rt"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    rt_dir.mkdir(parents=True, exist_ok=True)
    doc = json.loads(donor_json.read_text(encoding="utf-8"))
    doc["Header"]["ArchiveFileName"] = "santa_v2077\\entities\\santa_prop_gift.ent"
    dst_json = tmp_dir / "santa_prop_gift.ent.json"
    out_txt = json.dumps(doc, indent=2, ensure_ascii=False)
    _assert_no_ep1(out_txt, "santa_prop_gift.ent.json")
    dst_json.write_text(out_txt, encoding="utf-8")
    _run_wk(["convert", "deserialize", str(dst_json), "-o", str(out_dir)])
    assert out_ent.is_file() and out_ent.stat().st_size > 100
    _run_wk(["convert", "serialize", str(out_ent), "-o", str(rt_dir)])
    assert (rt_dir / "santa_prop_gift.ent.json").is_file()
    print(f"[Prop OK] {out_ent.name} ({out_ent.stat().st_size:,} B, military_case_a+k default sin loot vanilla)")
    return out_ent


def main() -> None:
    if PACK_STAGE.exists():
        shutil.rmtree(PACK_STAGE)
    TMP_JSON.mkdir(parents=True, exist_ok=True)
    OUT_MOD_DIR.mkdir(parents=True, exist_ok=True)

    # 0. Generar prop estático no-looteable santa_prop_gift.ent (sustituye mq049_gift_case.ent)
    build_static_gift_case_ent()

    # 1. Copiar los 35 binarios aprobados de Nicolás Noel (v0.9.13) -> mod 100 % autónomo
    assert SANTA_3D_STAGE.is_dir(), f"Falta {SANTA_3D_STAGE}"
    dst_santa3d = PACK_STAGE / "dev_santa_cp2077"
    shutil.copytree(SANTA_3D_STAGE, dst_santa3d)
    santa_cnt = sum(1 for p in dst_santa3d.rglob("*") if p.is_file())
    assert santa_cnt == 35, f"Se esperaban 35 archivos de Nicolás Noel v0.9.13, copiados: {santa_cnt}"
    print(f"[Copy OK] 35/35 binarios de Nicolás Noel v0.9.13 -> {dst_santa3d}")

    # 1b. Copiar actores JALI, workspots, props y santa_claus.app parcheado desde wolvenkit_src/archive
    assert SRC_ACTORS_ARCHIVE.is_dir(), f"Falta {SRC_ACTORS_ARCHIVE} (ejecuta generate_santa_actors.py primero)"
    actor_files = [
        p for p in SRC_ACTORS_ARCHIVE.rglob("*")
        if p.is_file() and p.suffix.lower() != ".json" and p.name != ".gitkeep"
    ]
    for src_f in actor_files:
        rel = src_f.relative_to(SRC_ACTORS_ARCHIVE)
        dst_f = PACK_STAGE / rel
        dst_f.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_f, dst_f)
    print(f"[Actors OK] {len(actor_files)} CR2W de actores/JALI/workspots/props -> {PACK_STAGE}")

    # 2. Compilar journal + loc ES/EN con verificación round-trip CR2W
    j_dir = PACK_STAGE / "santa_v2077" / "journal"
    l_dir = PACK_STAGE / "santa_v2077" / "localization"
    rt_dir = TMP_JSON / "rt"
    for d in (j_dir, l_dir, rt_dir):
        d.mkdir(parents=True, exist_ok=True)

    j_json_path = TMP_JSON / "santa_v2077.journal.json"
    j_txt = json.dumps(build_journal_json(), indent=2, ensure_ascii=False)
    _assert_no_ep1(j_txt, "santa_v2077.journal.json")
    j_json_path.write_text(j_txt, encoding="utf-8")
    _run_wk(["convert", "deserialize", str(j_json_path), "-o", str(j_dir)])
    j_bin = j_dir / "santa_v2077.journal"
    assert j_bin.is_file() and j_bin.stat().st_size > 100
    _run_wk(["convert", "serialize", str(j_bin), "-o", str(rt_dir)])
    assert (rt_dir / "santa_v2077.journal.json").is_file()
    print(f"[Journal OK] {j_bin.name} ({j_bin.stat().st_size:,} B)")

    es_map, en_map = build_loc_dicts()
    for fname, mapping in (("es-es.json", es_map), ("en-us.json", en_map)):
        depot = f"santa_v2077\\localization\\{fname}"
        lp = TMP_JSON / f"{fname}.json"
        ltxt = json.dumps(make_loc_json(depot, mapping), indent=2, ensure_ascii=False)
        _assert_no_ep1(ltxt, lp.name)
        lp.write_text(ltxt, encoding="utf-8")
        _run_wk(["convert", "deserialize", str(lp), "-o", str(l_dir)])
        lbin = l_dir / fname
        assert lbin.is_file() and lbin.stat().st_size > 100
        _run_wk(["convert", "serialize", str(lbin), "-o", str(rt_dir)])
        assert (rt_dir / f"{fname}.json").is_file()
        print(f"[Loc OK] {fname} ({len(mapping)} claves, {lbin.stat().st_size:,} B)")

    # 2b. Deserializar armas navideñas v1.1.0 + factory santa_items.csv hacia PACK_STAGE
    w_src_root = SRC_ACTORS_ARCHIVE / "santa_v2077" / "weapons"
    f_src_json = SRC_ACTORS_ARCHIVE / "santa_v2077" / "factories" / "santa_items.csv.json"
    if w_src_root.is_dir() and f_src_json.is_file():
        w_jsons = sorted(w_src_root.rglob("*.json"))
        for wj in w_jsons:
            rel_dir = wj.parent.relative_to(SRC_ACTORS_ARCHIVE)
            out_dir = PACK_STAGE / rel_dir
            out_dir.mkdir(parents=True, exist_ok=True)
            _assert_no_ep1(wj.read_text(encoding="utf-8"), str(wj))
            _run_wk(["convert", "deserialize", str(wj), "-o", str(out_dir)])
        f_out_dir = PACK_STAGE / "santa_v2077" / "factories"
        f_out_dir.mkdir(parents=True, exist_ok=True)
        _assert_no_ep1(f_src_json.read_text(encoding="utf-8"), str(f_src_json))
        _run_wk(["convert", "deserialize", str(f_src_json), "-o", str(f_out_dir)])
        assert (f_out_dir / "santa_items.csv").is_file(), "No se generó santa_items.csv"
        print(f"[Weapons OK] {len(w_jsons)} CR2W de armas navideñas + santa_items.csv compilados")

    # 3. Empaquetar SantaV2077.archive
    assert not list(PACK_STAGE.rglob("*.json")) or all(p.parent == l_dir for p in PACK_STAGE.rglob("*.json"))
    _run_wk(["pack", str(PACK_STAGE), "-o", str(OUT_MOD_DIR)])
    arch_path = OUT_MOD_DIR / "SantaV2077.archive"
    packed_def = OUT_MOD_DIR / f"{PACK_STAGE.name}.archive"
    if packed_def.exists() and packed_def != arch_path:
        if arch_path.exists():
            arch_path.unlink()
        packed_def.rename(arch_path)
    assert arch_path.is_file()

    proc = subprocess.run([str(WK_CLI), "archive", str(arch_path), "-l"], capture_output=True, text=True, check=False)
    entries = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith(("dev_santa_cp2077\\", "santa_v2077\\"))]
    expected_entries = sum(1 for p in PACK_STAGE.rglob("*") if p.is_file())
    assert len(entries) == expected_entries, f"Se esperaban {expected_entries} entradas en SantaV2077.archive, obtenidas: {len(entries)}"
    print(f"[Archive OK] {arch_path.name} ({arch_path.stat().st_size:,} B) | {len(entries)} entradas verificadas")

    # 4. Escribir SantaV2077.xl
    xl_path = OUT_MOD_DIR / "SantaV2077.xl"
    xl_path.write_text(
        "# S.A.N.T.A. v2.077 (SantaV2077) — ArchiveXL manifest\n"
        "journal:\n"
        "  - santa_v2077\\journal\\santa_v2077.journal\n"
        "factories:\n"
        "  - santa_v2077\\factories\\santa_items.csv\n"
        "localization:\n"
        "  onscreens:\n"
        "    en-us: santa_v2077\\localization\\en-us.json\n"
        "    es-es: santa_v2077\\localization\\es-es.json\n"
        "    es-mx: santa_v2077\\localization\\es-es.json\n",
        encoding="utf-8",
    )
    print(f"[XL OK] {xl_path}")


if __name__ == "__main__":
    main()
