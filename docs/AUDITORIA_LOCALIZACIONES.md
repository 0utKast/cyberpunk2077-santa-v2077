# Auditoría Geométrica 3D de Localizaciones — «S.A.N.T.A. v2.077» (`Heywood — The Glen`)

> **Estado:** **VERIFICADO IN-GAME** por el usuario (2026-12-19) e inscrito en [REGISTRO_LOCALIZACIONES_MODS.md](../../../docs/REGISTRO_LOCALIZACIONES_MODS.md).
> **Ajustes de campo aplicados:** `Spot 1` reubicado al punto más amplio capturado por el usuario en `captured_coords.txt` (`-1414.42, -764.33, 11.79, Yaw=15.3`); `Spot 2` reubicado ligeramente en plazoleta despejada (el punto inicial caía sobre un muro); `Spot 3` reubicado al patio abierto `Spot 3B` capturado en `captured_coords.txt` (el `Spot 3A` inicial caía en el vacío).

## 1. Resumen de Localizaciones Definitivas (*Heywood — The Glen*)

Todas cumplen **100 % Juego Base `2.x`** (`0` refs `ep1\`), **`>= 332 m`** de separación respecto a todos los mods previos y validación real a pie en Cyberpunk 2077.

| Escena | Rol | Coordenadas Definitivas `(X, Y, Z, Yaw)` | Origen | Dist. mín. a otros mods |
| :--- | :--- | :---: | :--- | :---: |
| **Spot 1 (Acto I)** | **Ricky «Chollos» Goya** + Rastro de 3 pistas | `(-1414.42, -764.33, 11.79, Yaw=15.3)` | `captured_coords.txt` (usuario, zona amplia) | **`435.8 m`** (`project_icarus 2.1`) |
| **Spot 2 (Acto II)** | **Nicolás Noel / S.A.N.T.A. v2.077** | `(-1529.58, -861.13, 7.68, Yaw=105.9)` | `captured_coords.txt` (usuario) | **`421 m`** (`project_icarus 2.1`) |
| **Spot 3 (Actos III–IV)** | **Patio del Relé Publicitario** (**Bárbara Cat** + 2 guardias + 2 nodos + consola) | `(-1625.98, -818.16, 7.74, Yaw=40.5)` | `captured_coords.txt` (usuario, zona 3B) | **`332 m`** (`project_icarus 2.1`) |

### Distancias Internas (Ritmo Compacto de ~20 min)
* `Spot 1 (Ricky) ↔ Spot 2 (Nicolás Noel)`: **`149.8 m`** (paseo directo hacia el suroeste).
* `Spot 2 (Nicolás Noel) ↔ Spot 3 (Relé Publicitario)`: **`62.5 m`** (acceso inmediato al sur para mantener el ritmo cómico).
* `Spot 1 (Ricky) ↔ Spot 3 (Relé Publicitario)`: **`204.5 m`**.
* *(Si en la prueba in-game preferimos mayor recorrido al clímax, `Spot 2 ↔ Spot 3B` son **`101.8 m`**.)*

---

## 2. Puntos Interactivos Reales Detectados en los Sectores

### Spot 1 — Plaza Comercial de Ricky «Chollos» Goya (`(-1414.42, -764.33, 11.79, Yaw=15.3)`)
* **Máquina expendedora #1 (Pista 1 — «Burrito Tibio con Cookies de 99 años»):**
  * `(-1410.74, -755.93, 11.85)` — `vending_machine_1.ent` (`vending_machine_a_burrito.mesh`), a **`6.4 m`** de Ricky.
* **Máquina expendedora #2 (apoyo visual / Pista 2 cercana):**
  * `(-1408.81, -754.56, 11.85)` — `vending_machine_1.ent` (`vending_machine_b_holobites_mproxy.mesh`), a **`8.6 m`** de Ricky.
* **Total de máquinas/kioscos en `35 m`:** `15` (entorno comercial auténtico de Night City).
* **Nota de raycast:** Al colocar terminales/paquetes en vivo, lanzar raycasts desde `<= Z + 0.55 m` para no aterrizar sobre toldos.

### Spot 2 — Plazoleta de Nicolás Noel / S.A.N.T.A. v2.077 (`(-1530.48, -863.12, 7.69)`)
* **Ancla despejada:** `0` sólidos en `5.0 m`, ideal para que el monóculo Kiroshi y los LEDs cian/rojo de **Nicolás Noel** destaquen sin obstáculos.
* **Quiosco y máquina expendedora vanilla para el Final B («Espíritu Libre en la Red»):**
  * `(-1513.71, -834.60, 8.68)` — `kiosk_custom_store.scene` (`29.2 m` NE del ancla base).
  * `(-1561.25, -863.94, 8.57)` — `vending_machine_1.ent` (`vending_machine_o_cirrus_mproxy.mesh`, `32.1 m` W del ancla base).

### Spot 3 — Patio del Relé Publicitario (`(-1544.42, -923.85, 8.70)`)
* **Espacio diáfano:** `0` sólidos en `6.0 m`, `0` peligros vanilla en `35 m`, **`0` máquinas/kioscos vanilla en `35 m`**.
* Permite desplegar cómodamente:
  * **Bárbara Cat** + **2 agentes armados de Liquidación de Marca**.
  * **2 nodos/servidores publicitarios** hackeables o destructibles.
  * **2 cámaras encadenadas** + **Consola Central del Relé** para la decisión de los 3 finales.

---

## 3. Lista de Comprobación para la Primera Prueba In-Game
- [ ] Teletransportar con el panel CET a **Spot 1**, **Spot 2** y **Spot 3** y comprobar que los 3 son zonas peatonales **sin tráfico rodado** y con **acceso a pie fluido**.
- [ ] Comprobar visualmente la orientación `yaw` exacta hacia la que deben mirar Ricky, Nicolás Noel y Bárbara Cat.
- [ ] Confirmar que no haya encuentros de NCPD/Valentinos cercanos que se activen durante los diálogos.
- [ ] Una vez validados in-game, inscribir los 3 puntos definitivos en `docs/REGISTRO_LOCALIZACIONES_MODS.md`.
