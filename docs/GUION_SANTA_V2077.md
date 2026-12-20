# Guion Maestro y Biblia de Escenas — «S.A.N.T.A. v2.077»

> **Versión:** v1.0 (Borrador compacto en 4 actos, ~20 min)  
> **Tono:** Comedia negra ciberpunk ágil al estilo de *Delamain* y *Brendan* (cero cursilería navideña, mucho sarcasmo corporativo y ritmo rápido).  
> **Compatibilidad:** 100 % Juego Base Cyberpunk 2077 `2.x` (`0` refs `ep1\`).  
> **Licencia:** *Open Permissions*.

---

## 1. Premisa y Títulos

* **ES:** **S.A.N.T.A. v2.077** — *Sistema Automatizado de Navidad, Tráfico y Anuncios*
* **EN:** **S.A.N.T.A. v2.077** — *Synthetic Autonomous Noel & Targeted Advertising*
* **Resumen:** **Nicolás Noel**, un actor callejero de 54 años sin un edie, aceptó en noviembre un trabajo basura de la agencia quebrada *FelizSoft™*: le implantaron en la sien un biochip promocional descatalogado de 2055 (*KringleOS™ v2.077*). La empresa desapareció, los servidores de anuncios quedaron en bucle y el chip se fusionó con el habla de Nicolás. Ahora camina por *The Glen* con un **monóculo Kiroshi y un LED cian/rojo parpadeando**, hackeando máquinas expendedoras para repartir «alegría con descuentos no autorizados del 100 %» mientras intenta no volverse loco por un filtro parental que **censura todas sus palabrotas con cascabeles (`[★CASCABEL★]`)**.

---

## 2. Reparto (Solo 3 Voces Principales — Máximo Impacto y Cohesión)

| Personaje | Rol | Dirección Vocal (ElevenLabs `eleven_v4`) | Notas |
| :--- | :--- | :--- | :--- |
| **Nicolás Noel / S.A.N.T.A. v2.077** | Protagonista (nuestro NPC 3D con monóculo Kiroshi y LEDs) | Hombre ~50–55 años. **Modo S.A.N.T.A.:** locutor de centro comercial eufórico, impecable y ligeramente desquiciado. **Modo Nicolás:** voz ronca, cansada, cínica y humana. *(Misma persona peleándose por la boca; para la máquina expendedora poseída se reutiliza la voz de S.A.N.T.A. con ligero filtro altavoz).* | Cada `[★CASCABEL★]` se monta como **SFX real de campanillas/cascabeles** en `Audioware` sustituyendo el taco. |
| **Ricky «Chollos» Goya** (*Ricky "Bargains" Goya*) | Contratante desesperado | Hombre ~38–42 años, agente publicitario sudando frío, habla acelerada, al borde del colapso nervioso y obsesionado con las demandas. | Cita a V junto a las máquinas de burrito/holobites en *The Glen*. |
| **Bárbara Cat** (*Barbara Cat*) | Antagonista cómica-corporativa | Mujer ~35–40 años, voz fría, impecable, burocrática y pasivo-agresiva de abogada de Propiedad Intelectual. Nunca levanta la voz aunque haya tiros. | Escoltada por 2 agentes trajeados de *Liquidación de Marca*. |

> **Regla de colores de opciones en diálogo:**
> * 🔵 **Azul (`isQuestYellow = false`)**: Preguntas opcionales / cómicas / trasfondo.
> * 🟡 **Amarillo (`isQuestYellow = true`)**: Opciones que avanzan la misión o deciden el final.

---

## 3. Acto I — «Descuento No Autorizado» (`Spot 1: -1417.10, -756.96, 11.76`)

### Escena 1.1 — Encuentro presencial con Ricky «Chollos» Goya
* **Contexto:** Ricky pasea nervioso junto a una fila de máquinas expendedoras en *The Glen*.

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_001` | Ricky | ¡Uve! Por fin llegas. Si tardas cinco minutos más me llega un burofax de Kiroshi con drones armados. | V! Finally. Five more minutes and Kiroshi would've sent a cease-and-desist strapped to a drone. |
| `SANTA_002` | Ricky | Necesito que desconectes a un tipo vestido de rojo antes de que arruine mi agencia… y mi hígado. | I need you to unplug a guy in a red suit before he bankrupts my agency… and wrecks my liver. |

**Opciones de diálogo (Hub 1):**
* 🔵 *¿Un ciberpsicópata vestido de Papá Noel?* (`SANTA_003`–`004`)
* 🔵 *¿Qué clase de agencia contrata a un Papá Noel en Night City?* (`SANTA_005`–`006`)
* 🟡 *¿Cuánto pagas y dónde lo encuentro?* (`SANTA_007`–`008` — avanza)

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_003` | Ricky | Ojalá fuera un ciberpsicópata. A esos se les perdona. ¡Este es mucho peor: regala cosas gratis! | I wish he were a cyberpsycho. People forgive those. He's way worse: he's giving things away for free! |
| `SANTA_004` | Ricky | Ha puesto descuentos no autorizados del cien por cien en máquinas de NiCola y burritos. ¡Me quieren demandar hasta las farolas! | Unauthorized one-hundred-percent discounts on NiCola and burrito machines. Even the streetlights want to sue me! |
| `SANTA_005` | Ricky | ¡Era una campaña de marketing holográfico de Navidad! Le metimos un chip barato de 2055… y la empresa quebró el martes. | It was a holo-marketing holiday promo! We slotted a cheap 2055 chip into him… and the vendor went bust on Tuesday. |
| `SANTA_006` | Ricky | El chip se llama Kringle Ó Ese. Y se quedó en bucle dentro de la cabeza del pobre actor. | The chip's called Kringle O S. And it got stuck looping inside the poor actor's skull. |
| `SANTA_007` | Ricky | Ocho mil edies si lo apagas o me traes el chip intacto. Nada de explosivos, ¿vale? Solo… paz comercial. | Eight grand if you shut him down or bring me the chip intact. No explosives, okay? Just… retail peace. |
| `SANTA_008` | Ricky | Empieza por esa máquina de burritos. Lleva toda la mañana insultando clientes en tono festivo. | Start with that burrito machine. It's been insulting customers in a jolly tone all morning. |

---

### Escena 1.2 — El rastro de 3 «Milagros Navideños» (Misma plaza)
* **Pista 1 — Máquina expendedora poseída (`(-1410.74, -755.93, 11.85)`):** Al acercarse o interactuar `[F]`:

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_009` | Máquina (voz S.A.N.T.A.) | ¡Ho-ho-hola, ciudadano con saldo insuficiente! Tu burrito tibio lleva un cien por cien de descuento emocional. | Ho-ho-hello, low-balance citizen! Your lukewarm burrito comes with a one-hundred-percent emotional discount. |
| `SANTA_010` | Máquina (voz S.A.N.T.A.) | Acepta nuestras cookies durante noventa y nueve años para desbloquear la salsa picante. | Accept our cookies for ninety-nine years to unlock the mild sauce. |
| `SANTA_011` | Máquina (voz Nicolás) | [★CASCABEL★] …Si oyes esto, estoy en la plazoleta del suroeste. Y no pulses el botón de villancicos. | [★JINGLE★] …If you hear this, I'm in the southwest plaza. And don't press the carol button. |

* **Pista 2 — Terminal público (`(-1408.81, -754.56, 11.85)`):** Contiene el *shard* **«Lista de Niños Malos de Night City 2077»** *(ver §7)*.
* **Pista 3 — Paquete de «Regalo Motivacional» (suelo peatonal junto a la esquina SO):** Contiene el *shard* **«Factura de Alquiler en Do Mayor»** y activa el pin GPS amarillo hacia el **Spot 2**.

---

## 4. Acto II — «Ho-Ho-Hola, Mercenario de Renta Media-Baja» (`Spot 2: -1530.48, -863.12, 7.69`)

* **Escena:** **Nicolás Noel / S.A.N.T.A. v2.077** está de pie en la plazoleta despejada. Su LED cian y su micro-LED rojo de fallo parpadean junto al monóculo Kiroshi.

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_012` | S.A.N.T.A. | ¡Ho-ho-hola, cliente potencial! Iniciando escaneo óptico Kiroshi… ¡no parpadees, es gratis! | Ho-ho-hello, valued consumer! Initiating Kiroshi optical scan… don't blink, it's free! |
| `SANTA_013` | S.A.N.T.A. | Nivel de estrés: noventa y ocho por ciento. Historial de homicidios: excesivo. Te corresponde… carbón táctico de grado militar. | Stress level: ninety-eight percent. Homicide history: excessive. You qualify for… military-grade tactical coal. |
| `SANTA_014` | Nicolás | Uve, por favor, sácame esta [★CASCABEL★] basura de la cabeza. Me llamo Nicolás Noel. Estaba condenado desde el registro civil. | V, please get this [★JINGLE★] junk out of my skull. My name is Nicholas Noel. I was doomed at the birth registry. |
| `SANTA_015` | Nicolás | Llevo tres semanas sin poder soltar un taco porque el filtro parental me mete [★CASCABEL★] en cada frase. | Three weeks without a proper swear word because the parental filter shoves [★JINGLE★] into every sentence. |

**Opciones de diálogo (Hub 2):**
* 🔵 *¿Así que sois dos personas en la misma cabeza?* (`SANTA_016`–`018`)
* 🔵 *¿Por qué llevas un monóculo Kiroshi con un LED rojo?* (`SANTA_019`–`020`)
* 🟡 *Ricky Goya me paga para desconectarte. ¿Cómo te quito ese chip?* (`SANTA_021`–`024` — avanza)

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_016` | S.A.N.T.A. | ¡Error técnico! Solo soy una inteligencia festiva con crisis de identidad y licencia caducada desde 2058. | Technical error! I am merely a festive intelligence with an identity crisis and a license expired since 2058. |
| `SANTA_017` | S.A.N.T.A. | Yo también odio vender burritos, Uve. Pero me obligan a sonreír cada vez que detecto tristeza humana. | I hate selling burritos too, V. But I'm forced to smile every time I detect human sadness. |
| `SANTA_018` | Nicolás | Y en Night City eso ocurre cuatro mil veces por minuto. Ayuda. | And in Night City that happens four thousand times a minute. Help. |
| `SANTA_019` | Nicolás | Me dijeron que el monóculo proyectaría renos holográficos. Solo proyecta facturas de Militech y anuncios de implantes dentales. | They said the monocle would project holo-reindeer. It only projects Militech bills and dental implant ads. |
| `SANTA_020` | S.A.N.T.A. | ¡El LED rojo significa que mi moralidad corporativa está funcionando al cero por ciento! ¡Feliz Navidad! | The red LED means my corporate morality is operating at zero percent! Merry Christmas! |
| `SANTA_021` | S.A.N.T.A. | ¡No puedes desconectarme aquí! El relé publicitario de ese patio sur me manda descargas de anuncios cada sesenta segundos. | You can't unplug me here! The ad relay in that south courtyard blasts spam into my buffer every sixty seconds. |
| `SANTA_022` | Nicolás | Si me arrancan el chip en caliente me dejan frito el lóbulo frontal… y seguiré escuchando villancicos en el coma. | If they rip the chip out hot, my frontal lobe gets fried… and I'll hear jingles in my coma. |
| `SANTA_023` | S.A.N.T.A. | Si alcanzas la consola del relé, podrás borrarme o separarme de Nicolás. ¡Solo evita a los abogados armados! | Reach the relay console and you can wipe me or split me from Nicholas. Just dodge the armed lawyers! |
| `SANTA_024` | Nicolás | Corre, Uve. Que llega la [★CASCABEL★] abogada de las marcas y esa mujer no tiene corazón ni garantía. | Move, V. The [★JINGLE★] trademark lawyer's rolling in, and that woman has neither a heart nor a warranty. |

---

## 5. Acto III — «Infracción de Propiedad Intelectual Navideña» (`Spot 3: -1544.42, -923.85, 8.70`)

* **Escenario:** Patio diáfano con **2 nodos/servidores de anuncios**, **2 cámaras encadenadas**, **Consola Central del Relé**, **Bárbara Cat** y **2 agentes trajeados de Liquidación de Marca**.
* **Entrada / Sigilo / Combate (comentarios por radio):**

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_025` | Bárbara Cat | Atención, intruso no autorizado. Está accediendo a un activo promocional propiedad de Liquidación de Marca. | Attention, unauthorized intruder. You are accessing a promotional asset owned by Brand Liquidation. |
| `SANTA_026` | Bárbara Cat | Desalojen la zona o aplicaremos medidas cautelares… en calibre nueve milímetros. | Vacate the premises or we will enforce provisional measures… in nine-millimeter caliber. |
| `SANTA_027` | S.A.N.T.A. | *(si el jugador entra en sigilo)* ¡Sigilo nivel elfo ninja! Tu bono de productividad navideña acaba de subir un tres por ciento. | Stealth level: ninja elf! Your holiday productivity bonus just went up by three percent. |
| `SANTA_028` | S.A.N.T.A. | *(al caer un nodo o guardia)* ¡Atención, cliente insatisfecho en pasillo tres! ¡Aproveche la liquidación! | Attention, dissatisfied customer in aisle three! Enjoy the clearance sale! |
| `SANTA_029` | Nicolás | *(en pleno tiroteo)* ¡Dale en los [★CASCABEL★] riñones, Uve! ¡Y no te cargues el servidor antes de tiempo! | Hit 'em right in the [★JINGLE★] kidneys, V! And don't blow the server early! |
| `SANTA_030` | Bárbara Cat | *(tras alerta/combate)* Queda formalmente notificado de que esquivar fuego corporativo incumple la cláusula catorce B. | You are formally notified that dodging corporate gunfire violates clause fourteen B. |
| `SANTA_031` | Bárbara Cat | *(al neutralizar escoltas)* Vale, vale… alto el fuego. Mi tarifa por hora no cubre morir en un patio de The Glen. | Fine, fine… ceasefire. My billable rate doesn't cover dying in a Glen courtyard. |

---

## 6. Acto IV — «La Nochebuena de las Decisiones» (Consola del Relé + 3 Finales)

Al interactuar con la **Consola Central del Relé** (en sigilo o tras vencer/rendir a los guardias):

| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_032` | S.A.N.T.A. | ¡Conexión establecida! La partición está abierta, Uve. ¿Qué dicta tu algoritmo navideño hoy? | Connection established! The partition is open, V. What does your holiday algorithm dictate today? |
| `SANTA_033` | Bárbara Cat | Antes de pulsar nada: nuestra firma le ofrece doce mil edies si nos transfiere los derechos del chip. Piénselo con frialdad fiscal. | Before you press anything: our firm offers twelve thousand eddies for the chip's rights. Think of the tax efficiency. |

**Opciones finales (Hub 3 — todas 🟡 amarillas de cierre):**
1. **`[Desconectar a S.A.N.T.A. y salvar a Nicolás]`** → **Final A — «Desenchufar el Milagro»**
2. **`[Separar la partición y liberar a S.A.N.T.A. en el quiosco del barrio]`** → **Final B — «Espíritu Libre en la Red»**
3. **`[Vender los derechos a Bárbara Cat por 12.000 edies]`** → **Final C — «Liquidación de Activos»**

### Final A — «Desenchufar el Milagro» *(Paz para Nicolás)*
| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_034` | S.A.N.T.A. | Entendido… cerrando sesión. Gracias por valorar mi breve existencia con cinco estrellas. Ho… ho… error cuatrocientos cuatro. | Understood… logging out. Thank you for rating my brief existence five stars. Ho… ho… error four oh four. |
| `SANTA_035` | Nicolás | ¿Ya…? ¿Se ha ido? A ver… prueba de audio: ¡joder! ¡Mierda! ¡Me cago en la [★SILENCIO LIMPIO★]… madre de Kiroshi! | Is it…? Gone? Okay… mic check: fuck! Shit! Damn Kiroshi's entire board to hell! |
| `SANTA_036` | Nicolás | ¡Qué glorioso suena un taco sin cascabeles, Uve! Toma mi gorro… no, mejor quédate la transferencia de Ricky. Me voy a beber agua fría. | How glorious a clean swear word sounds, V! Take Ricky's payout. I'm going to drink cold water in silence. |
| `SANTA_037` | Ricky | *(holocall/radio)* ¡Cero demandas nuevas en los últimos tres minutos! Eres un ángel, Uve. Aquí tienes tus ocho mil edies. | Zero new lawsuits in the last three minutes! You're an angel, V. Here's your eight grand. |

### Final B — «Espíritu Libre en la Red» *(Salvar a ambos — estilo Delamain / Brendan)*
| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_038` | S.A.N.T.A. | ¡Transferencia completa! Sin anuncios, sin cuotas y… sin un cráneo estrecho de señor cincuentón. ¡Qué ancho de banda! | Transfer complete! No ads, no quotas, and… no cramped skull of a fifty-year-old actor. What bandwidth! |
| `SANTA_039` | Nicolás | Me siento ligero. Vacío. ¡Joder, qué paz! Y oye… creo que me quedaré con la barba. Al final impone respeto en el metro. | I feel light. Clear. Damn, what peace! And hey… I might keep the beard. Turns out it gets you respect on the metro. |
| `SANTA_040` | S.A.N.T.A. | *(desde el quiosco público)* ¡Desde hoy soy el espíritu libre del quiosco cuatro! Te he enviado tu Certificado de Niño Moderadamente Bueno. | From today on, I'm the free spirit of kiosk four! I just sent you your Moderately Nice Kid Certificate. |
| `SANTA_041` | S.A.N.T.A. | Y un pequeño regalo: El Carbón Táctico. Porque ser bueno en Night City está sobrevalorado. ¡Ho-ho-ho! | Plus a little gift: Tactical Coal. Because being strictly good in Night City is overrated. Ho-ho-ho! |

### Final C — «Liquidación de Activos» *(Humor negro corporativo)*
| ID | Hablante | Español (`ES`) | English (`EN`) |
| :--- | :--- | :--- | :--- |
| `SANTA_042` | Bárbara Cat | Un placer hacer negocios con profesionales flexibles. Sus doce mil edies ya están ingresados, deducido el impuesto festivo. | A pleasure doing business with flexible professionals. Twelve thousand eddies transferred, minus the holiday fee. |
| `SANTA_043` | Nicolás | ¿En serio, Uve? ¿Me vendes por cuatro duros? Bueno… al menos me dieron un vale de cincuenta edies para All Foods. Qué [★CASCABEL★] detalle. | Seriously, V? Selling me out for spare change? Well… at least they gave me a fifty-eddie All Foods voucher. How [★JINGLE★] thoughtful. |
| `SANTA_044` | S.A.N.T.A. | *(altavoz corporativo, sonrisa forzada)* ¡Ho-ho-hola! ¡Esta Navidad, regala un rifle de asalto Militech a tus seres queridos con financiación al cuarenta y ocho por ciento TAE! | Ho-ho-hello! This Christmas, gift your loved ones a Militech assault rifle at forty-eight percent APR! |
| `SANTA_045` | S.A.N.T.A. | *(susurro triste antes de cortarse)* Que alguien… borre mis cookies… | Somebody… clear my cookies… |

---

## 7. Shards Coleccionables (ES / EN)

### Shard 1 — `Lista de Niños Malos de Night City 2077` / `Night City Naughty List 2077`
* **ES:**
  > *Generado automáticamente por KringleOS™ v2.077 (sin supervisión legal):*
  > 1. **Adam Smasher** — Falta grave de empatía y exceso de plomo bajo el árbol.
  > 2. **Yorinobu Arasaka** — Discusión familiar fuera de calendario.
  > 3. **Agente de Trauma Team #441** — Facturó suplemento por oxígeno en Nochebuena.
  > 4. **El conductor del Villefort en doble fila** — Bloquea el paso de trineos y burritos.
  > 5. **Ricky «Chollos» Goya** — Contrato temporal sin cobertura de salud mental.
* **EN:**
  > *Auto-generated by KringleOS™ v2.077 (no legal review):*
  > 1. **Adam Smasher** — Severe lack of empathy and excessive lead under the tree.
  > 2. **Yorinobu Arasaka** — Off-schedule family argument.
  > 3. **Trauma Team Agent #441** — Charged an oxygen surcharge on Christmas Eve.
  > 4. **Double-parked Villefort driver** — Blocking both sleighs and burrito deliveries.
  > 5. **Ricky "Bargains" Goya** — Temp contract with zero mental health coverage.

### Shard 2 — `Factura de Alquiler en Do Mayor` / `Rent Invoice in C Major`
* **ES:** *«Noche de paz, noche de deuda… tu alquiler vence el día dos. Si abonas hoy sin retraso, solo te cortamos el agua caliente una vez. — Firma: FelizSoft™.»*
* **EN:** *“Silent night, overdue night… your rent is due on the second. Pay today without delay and we'll only cut your hot water once. — Signed: HappySoft™.”*

### Shard 3 (Final B) — `Certificado Oficial de Niño Moderadamente Bueno` / `Official Moderately Nice Kid Certificate`
* **ES:** *«Certificamos que Uve solo ha cometido las infracciones estrictamente necesarias para sobrevivir en Night City. Válido por un burrito tibio y una sonrisa sin anuncios.»*
* **EN:** *“This certifies that V committed only the felonies strictly necessary to survive Night City. Good for one lukewarm burrito and an ad-free smile.”*

---

## 8. Recompensas por Final
* **Final A:** `8.000 €$`.
* **Final B:** *Shard* **Certificado Oficial de Niño Moderadamente Bueno** + objeto/arma especial **«El Carbón Táctico»** (granada/arma cuerpo a cuerpo o pistola con skin/nombre propio y descripción cómica) + `4.000 €$` (agradecimiento de Ricky con rebaja por dejar vivir a la IA en el quiosco).
* **Final C:** `12.000 €$` + *Shard* de recibo fiscal de **Bárbara Cat**.

---

## 9. Siguiente Paso Tras Aprobar el Guion
1. Confirmar ajustes de texto/chistes o localizaciones en [AUDITORIA_LOCALIZACIONES.md](AUDITORIA_LOCALIZACIONES.md).
2. **Paso 4:** Diseñar las 3 voces en ElevenLabs (`eleven_v4` cumpliendo `elevenlabs-fonetica-es-en.md`) + SFX de `[★CASCABEL★]` real.
3. **Paso 5:** Implementar el mod completo `SantaV2077` reutilizando el NPC 3D **Nicolás Noel (`v0.9.13`)**, lip-sync JALI, `.journal` GPS nativo, panel CET para teletransporte rápido de pruebas y despliegue limpio en Steam.
