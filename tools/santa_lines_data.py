# -*- coding: utf-8 -*-
"""
Las 45 líneas completas ES/EN de «S.A.N.T.A. v2.077» (SantaV2077).
Incluye:
  - speaker: "nicolas" | "ricky" | "barbara"
  - mode: "clean" | "pa_speaker"
  - stability: 0.0 (expresivo con marcadores eleven_v4) o 0.5 (frío/controlado)
  - es_sub / en_sub: subtítulos limpios in-game
  - es_tts / en_tts: locución validada fonéticamente (sin dígitos crudos en ES, "Uve",
    siglas naturales/deletreadas, marcadores eleven_v4 y {{CASCABEL}} para empalme SFX).
"""

from __future__ import annotations

SANTA_LINES: list[dict[str, object]] = [
    # ── Acto I — Ricky «Chollos» Goya ──
    {
        "id": "santa_001", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "¡V! Por fin llegas. Si tardas cinco minutos más me llega un burofax de Kiroshi con drones armados.",
        "es_tts": "[panicked] ¡Uve! Por fin llegas. Si tardas cinco minutos más... me llega un burofax de Kiroshi con drones armados.",
        "en_sub": "V! Finally. Five more minutes and Kiroshi would've sent a cease-and-desist strapped to a drone.",
        "en_tts": "[panicked] V! Finally. Five more minutes and Kiroshi would've sent a cease-and-desist... strapped to a drone.",
    },
    {
        "id": "santa_002", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Necesito que desconectes a un tipo vestido de rojo antes de que arruine mi agencia… y mi hígado.",
        "es_tts": "[stressed] Necesito que desconectes a un tipo vestido de rojo antes de que arruine mi agencia... y mi hígado.",
        "en_sub": "I need you to unplug a guy in a red suit before he bankrupts my agency… and wrecks my liver.",
        "en_tts": "[stressed] I need you to unplug a guy in a red suit before he bankrupts my agency... and wrecks my liver.",
    },
    {
        "id": "santa_003", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Ojalá fuera un ciberpsicópata. A esos se les perdona. ¡Este es mucho peor: regala cosas gratis!",
        "es_tts": "[frustrated] Ojalá fuera un ciberpsicópata. A esos se les perdona. ¡Este es MUCHO peor... regala cosas gratis!",
        "en_sub": "I wish he were a cyberpsycho. People forgive those. He's way worse: he's giving things away for free!",
        "en_tts": "[frustrated] I wish he were a cyberpsycho. People forgive those. He's WAY worse... he's giving things away for free!",
    },
    {
        "id": "santa_004", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Ha puesto descuentos no autorizados del cien por cien en máquinas de NiCola y burritos. ¡Me quieren demandar hasta las farolas!",
        "es_tts": "[panicked] Ha puesto descuentos no autorizados del cien por cien en máquinas de NiCola y burritos. ¡Me quieren demandar hasta las farolas!",
        "en_sub": "Unauthorized one-hundred-percent discounts on NiCola and burrito machines. Even the streetlights want to sue me!",
        "en_tts": "[panicked] Unauthorized one-hundred-percent discounts on NiCola and burrito machines. Even the streetlights want to sue me!",
    },
    {
        "id": "santa_005", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Era una campaña de marketing holográfico de Navidad! Le metimos un chip barato de 2055… y la empresa quebró el martes.",
        "es_tts": "[defensive] ¡Era una campaña de marketing holográfico de Navidad! Le metimos un chip barato de dos mil cincuenta y cinco... y la empresa quebró el martes.",
        "en_sub": "It was a holo-marketing holiday promo! We slotted a cheap 2055 chip into him… and the vendor went bust on Tuesday.",
        "en_tts": "[defensive] It was a holo-marketing holiday promo! We slotted a cheap twenty fifty-five chip into him... and the vendor went bust on Tuesday.",
    },
    {
        "id": "santa_006", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "El chip se llama KringleOS. Y se quedó en bucle dentro de la cabeza del pobre actor.",
        "es_tts": "[sighs] El chip se llama Kringle \"o ese\". Y se quedó en bucle dentro de la cabeza del pobre actor.",
        "en_sub": "The chip's called KringleOS. And it got stuck looping inside the poor actor's skull.",
        "en_tts": "[sighs] The chip's called Kringle O S. And it got stuck looping inside the poor actor's skull.",
    },
    {
        "id": "santa_007", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Ocho mil edies si lo apagas o me traes el chip intacto. Nada de explosivos, ¿vale? Solo… paz comercial.",
        "es_tts": "[pleading] Ocho mil edies si lo apagas o me traes el chip intacto. Nada de explosivos, ¿vale? Solo... paz comercial.",
        "en_sub": "Eight grand if you shut him down or bring me the chip intact. No explosives, okay? Just… retail peace.",
        "en_tts": "[pleading] Eight grand if you shut him down or bring me the chip intact. No explosives, okay? Just... retail peace.",
    },
    {
        "id": "santa_008", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Empieza por esa máquina de burritos. Lleva toda la mañana insultando clientes en tono festivo.",
        "es_tts": "[tired] Empieza por esa máquina de burritos. Lleva toda la mañana insultando clientes en tono festivo.",
        "en_sub": "Start with that burrito machine. It's been insulting customers in a jolly tone all morning.",
        "en_tts": "[tired] Start with that burrito machine. It's been insulting customers in a jolly tone all morning.",
    },

    # ── Acto I — Máquina expendedora poseída (voz Nicolás/S.A.N.T.A. + filtro altavoz) ──
    {
        "id": "santa_009", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Ho-ho-hola, ciudadano con saldo insuficiente! Tu burrito tibio lleva un cien por cien de descuento emocional.",
        "es_tts": "[cheerfully] ¡Ho-ho-hola, ciudadano con saldo insuficiente! Tu burrito tibio lleva un cien por cien de descuento emocional.",
        "en_sub": "Ho-ho-hello, low-balance citizen! Your lukewarm burrito comes with a one-hundred-percent emotional discount.",
        "en_tts": "[cheerfully] Ho-ho-hello, low-balance citizen! Your lukewarm burrito comes with a one-hundred-percent emotional discount.",
    },
    {
        "id": "santa_010", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "Acepta nuestras cookies durante noventa y nueve años para desbloquear la salsa picante.",
        "es_tts": "[cheerfully] Acepta nuestras cookies durante noventa y nueve años... para desbloquear la salsa picante.",
        "en_sub": "Accept our cookies for ninety-nine years to unlock the mild sauce.",
        "en_tts": "[cheerfully] Accept our cookies for ninety-nine years... to unlock the mild sauce.",
    },
    {
        "id": "santa_011", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "[★CASCABEL★] …Si oyes esto, estoy en la plazoleta del suroeste. Y no pulses el botón de villancicos.",
        "es_tts": "{{CASCABEL}}[tired] ...Si oyes esto, estoy en la plazoleta del suroeste. Y no pulses el botón de villancicos.",
        "en_sub": "[★JINGLE★] …If you hear this, I'm in the southwest plaza. And don't press the carol button.",
        "en_tts": "{{CASCABEL}}[tired] ...If you hear this, I'm in the southwest plaza. And don't press the carol button.",
    },

    # ── Acto II — Encuentro con Nicolás Noel / S.A.N.T.A. v2.077 ──
    {
        "id": "santa_012", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Ho-ho-hola, cliente potencial! Iniciando escaneo óptico Kiroshi… ¡no parpadees, es gratis!",
        "es_tts": "[cheerfully] ¡Ho-ho-hola, cliente potencial! Iniciando escaneo óptico Kiroshi... ¡no parpadees, es gratis!",
        "en_sub": "Ho-ho-hello, valued consumer! Initiating Kiroshi optical scan… don't blink, it's free!",
        "en_tts": "[cheerfully] Ho-ho-hello, valued consumer! Initiating Kiroshi optical scan... don't blink, it's free!",
    },
    {
        "id": "santa_013", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Nivel de estrés: noventa y ocho por ciento. Historial de homicidios: excesivo. Te corresponde… carbón táctico de grado militar.",
        "es_tts": "[excited] Nivel de estrés: noventa y ocho por ciento. Historial de homicidios: excesivo. Te corresponde... ¡carbón táctico de grado militar!",
        "en_sub": "Stress level: ninety-eight percent. Homicide history: excessive. You qualify for… military-grade tactical coal.",
        "en_tts": "[excited] Stress level: ninety-eight percent. Homicide history: excessive. You qualify for... military-grade tactical coal!",
    },
    {
        "id": "santa_014", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "V, por favor, sácame esta [★CASCABEL★] basura de la cabeza. Me llamo Nicolás Noel. Estaba condenado desde el registro civil.",
        "es_tts": "[exhausted] Uve, por favor, sácame esta {{CASCABEL}} basura de la cabeza. [sighs] Me llamo Nicolás Noel. Estaba condenado desde el registro civil.",
        "en_sub": "V, please get this [★JINGLE★] junk out of my skull. My name is Nicholas Noel. I was doomed at the birth registry.",
        "en_tts": "[exhausted] V, please get this {{CASCABEL}} junk out of my skull. [sighs] My name is Nicholas Noel. I was doomed at the birth registry.",
    },
    {
        "id": "santa_015", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Llevo tres semanas sin poder soltar un taco porque el filtro parental me mete [★CASCABEL★] en cada frase.",
        "es_tts": "[frustrated] Llevo tres semanas sin poder soltar un taco porque el filtro parental me mete {{CASCABEL}} en cada frase.",
        "en_sub": "Three weeks without a proper swear word because the parental filter shoves [★JINGLE★] into every sentence.",
        "en_tts": "[frustrated] Three weeks without a proper swear word because the parental filter shoves {{CASCABEL}} into every sentence.",
    },
    {
        "id": "santa_016", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Error técnico! Solo soy una inteligencia festiva con crisis de identidad y licencia caducada desde 2058.",
        "es_tts": "[cheerfully] ¡Error técnico! Solo soy una inteligencia festiva con crisis de identidad y licencia caducada desde dos mil cincuenta y ocho.",
        "en_sub": "Technical error! I am merely a festive intelligence with an identity crisis and a license expired since 2058.",
        "en_tts": "[cheerfully] Technical error! I am merely a festive intelligence with an identity crisis and a license expired since twenty fifty-eight.",
    },
    {
        "id": "santa_017", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Yo también odio vender burritos, V. Pero me obligan a sonreír cada vez que detecto tristeza humana.",
        "es_tts": "[reflective] Yo también odio vender burritos, Uve. Pero me obligan a sonreír cada vez que detecto tristeza humana.",
        "en_sub": "I hate selling burritos too, V. But I'm forced to smile every time I detect human sadness.",
        "en_tts": "[reflective] I hate selling burritos too, V. But I'm forced to smile every time I detect human sadness.",
    },
    {
        "id": "santa_018", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Y en Night City eso ocurre cuatro mil veces por minuto. Ayuda.",
        "es_tts": "[tired] Y en Night City eso ocurre cuatro mil veces por minuto. [sighs] Ayuda.",
        "en_sub": "And in Night City that happens four thousand times a minute. Help.",
        "en_tts": "[tired] And in Night City that happens four thousand times a minute. [sighs] Help.",
    },
    {
        "id": "santa_019", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Me dijeron que el monóculo proyectaría renos holográficos. Solo proyecta facturas de Militech y anuncios de implantes dentales.",
        "es_tts": "[sarcastic] Me dijeron que el monóculo proyectaría renos holográficos. Solo proyecta facturas de Militech y anuncios de implantes dentales.",
        "en_sub": "They said the monocle would project holo-reindeer. It only projects Militech bills and dental implant ads.",
        "en_tts": "[sarcastic] They said the monocle would project holo-reindeer. It only projects Militech bills and dental implant ads.",
    },
    {
        "id": "santa_020", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡El LED rojo significa que mi moralidad corporativa está funcionando al cero por ciento! ¡Feliz Navidad!",
        "es_tts": "[cheerfully] ¡El led rojo significa que mi moralidad corporativa está funcionando al cero por ciento! ¡Feliz Navidad!",
        "en_sub": "The red LED means my corporate morality is operating at zero percent! Merry Christmas!",
        "en_tts": "[cheerfully] The red L E D means my corporate morality is operating at zero percent! Merry Christmas!",
    },
    {
        "id": "santa_021", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡No puedes desconectarme aquí! El relé publicitario de ese patio sur me manda descargas de anuncios cada sesenta segundos.",
        "es_tts": "[serious] ¡No puedes desconectarme aquí! El relé publicitario de ese patio sur me manda descargas de anuncios cada sesenta segundos.",
        "en_sub": "You can't unplug me here! The ad relay in that south courtyard blasts spam into my buffer every sixty seconds.",
        "en_tts": "[serious] You can't unplug me here! The ad relay in that south courtyard blasts spam into my buffer every sixty seconds.",
    },
    {
        "id": "santa_022", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Si me arrancan el chip en caliente me dejan frito el lóbulo frontal… y seguiré escuchando villancicos en el coma.",
        "es_tts": "[worried] Si me arrancan el chip en caliente me dejan frito el lóbulo frontal... y seguiré escuchando villancicos en el coma.",
        "en_sub": "If they rip the chip out hot, my frontal lobe gets fried… and I'll hear jingles in my coma.",
        "en_tts": "[worried] If they rip the chip out hot, my frontal lobe gets fried... and I'll hear jingles in my coma.",
    },
    {
        "id": "santa_023", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Si alcanzas la consola del relé, podrás borrarme o separarme de Nicolás. ¡Solo evita a los abogados armados!",
        "es_tts": "[cheerfully] Si alcanzas la consola del relé, podrás borrarme o separarme de Nicolás. ¡Solo evita a los abogados armados!",
        "en_sub": "Reach the relay console and you can wipe me or split me from Nicholas. Just dodge the armed lawyers!",
        "en_tts": "[cheerfully] Reach the relay console and you can wipe me or split me from Nicholas. Just dodge the armed lawyers!",
    },
    {
        "id": "santa_024", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Corre, V. Que llega la [★CASCABEL★] abogada de las marcas y esa mujer no tiene corazón ni garantía.",
        "es_tts": "[urgent] Corre, Uve. Que llega la {{CASCABEL}} abogada de las marcas y esa mujer no tiene corazón ni garantía.",
        "en_sub": "Move, V. The [★JINGLE★] trademark lawyer's rolling in, and that woman has neither a heart nor a warranty.",
        "en_tts": "[urgent] Move, V. The {{CASCABEL}} trademark lawyer's rolling in, and that woman has neither a heart nor a warranty.",
    },

    # ── Acto III — Patio del Relé Publicitario / Bárbara Cat ──
    {
        "id": "santa_025", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Atención, intruso no autorizado. Está accediendo a un activo promocional propiedad de Liquidación de Marca.",
        "es_tts": "[coldly] Atención, intruso no autorizado. Está accediendo a un activo promocional propiedad de Liquidación de Marca.",
        "en_sub": "Attention, unauthorized intruder. You are accessing a promotional asset owned by Brand Liquidation.",
        "en_tts": "[coldly] Attention, unauthorized intruder. You are accessing a promotional asset owned by Brand Liquidation.",
    },
    {
        "id": "santa_026", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Desalojen la zona o aplicaremos medidas cautelares… en calibre nueve milímetros.",
        "es_tts": "[coldly] Desalojen la zona o aplicaremos medidas cautelares... en calibre nueve milímetros.",
        "en_sub": "Vacate the premises or we will enforce provisional measures… in nine-millimeter caliber.",
        "en_tts": "[coldly] Vacate the premises or we will enforce provisional measures... in nine-millimeter caliber.",
    },
    {
        "id": "santa_027", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Sigilo nivel elfo ninja! Tu bono de productividad navideña acaba de subir un tres por ciento.",
        "es_tts": "[whispering] ¡Sigilo nivel elfo ninja! Tu bono de productividad navideña acaba de subir un tres por ciento.",
        "en_sub": "Stealth level: ninja elf! Your holiday productivity bonus just went up by three percent.",
        "en_tts": "[whispering] Stealth level: ninja elf! Your holiday productivity bonus just went up by three percent.",
    },
    {
        "id": "santa_028", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Atención, cliente insatisfecho en pasillo tres! ¡Aproveche la liquidación!",
        "es_tts": "[cheerfully] ¡Atención, cliente insatisfecho en pasillo tres! ¡Aproveche la liquidación!",
        "en_sub": "Attention, dissatisfied customer in aisle three! Enjoy the clearance sale!",
        "en_tts": "[cheerfully] Attention, dissatisfied customer in aisle three! Enjoy the clearance sale!",
    },
    {
        "id": "santa_029", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Dale en los [★CASCABEL★] riñones, V! ¡Y no te cargues el servidor antes de tiempo!",
        "es_tts": "[excited] ¡Dale en los {{CASCABEL}} riñones, Uve! ¡Y no te cargues el servidor antes de tiempo!",
        "en_sub": "Hit 'em right in the [★JINGLE★] kidneys, V! And don't blow the server early!",
        "en_tts": "[excited] Hit 'em right in the {{CASCABEL}} kidneys, V! And don't blow the server early!",
    },
    {
        "id": "santa_030", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Queda formalmente notificado de que esquivar fuego corporativo incumple la cláusula catorce B.",
        "es_tts": "[coldly] Queda formalmente notificado de que esquivar fuego corporativo incumple la cláusula catorce \"be\".",
        "en_sub": "You are formally notified that dodging corporate gunfire violates clause fourteen B.",
        "en_tts": "[coldly] You are formally notified that dodging corporate gunfire violates clause fourteen B.",
    },
    {
        "id": "santa_031", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Vale, vale… alto el fuego. Mi tarifa por hora no cubre morir en un patio de The Glen.",
        "es_tts": "[sighs] Vale, vale... alto el fuego. Mi tarifa por hora no cubre morir en un patio de The Glen.",
        "en_sub": "Fine, fine… ceasefire. My billable rate doesn't cover dying in a Glen courtyard.",
        "en_tts": "[sighs] Fine, fine... ceasefire. My billable rate doesn't cover dying in a Glen courtyard.",
    },

    # ── Acto IV — Consola del Relé y los 3 Finales ──
    {
        "id": "santa_032", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Conexión establecida! La partición está abierta, V. ¿Qué dicta tu algoritmo navideño hoy?",
        "es_tts": "[cheerfully] ¡Conexión establecida! La partición está abierta, Uve. ¿Qué dicta tu algoritmo navideño hoy?",
        "en_sub": "Connection established! The partition is open, V. What does your holiday algorithm dictate today?",
        "en_tts": "[cheerfully] Connection established! The partition is open, V. What does your holiday algorithm dictate today?",
    },
    {
        "id": "santa_033", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Antes de pulsar nada: nuestra firma le ofrece doce mil edies si nos transfiere los derechos del chip. Piénselo con frialdad fiscal.",
        "es_tts": "[coldly] Antes de pulsar nada: nuestra firma le ofrece doce mil edies si nos transfiere los derechos del chip. Piénselo con frialdad fiscal.",
        "en_sub": "Before you press anything: our firm offers twelve thousand eddies for the chip's rights. Think of the tax efficiency.",
        "en_tts": "[coldly] Before you press anything: our firm offers twelve thousand eddies for the chip's rights. Think of the tax efficiency.",
    },

    # Final A — Desenchufar el Milagro
    {
        "id": "santa_034", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Entendido… cerrando sesión. Gracias por valorar mi breve existencia con cinco estrellas. Ho… ho… error cuatrocientos cuatro.",
        "es_tts": "[quietly] Entendido... cerrando sesión. Gracias por valorar mi breve existencia con cinco estrellas. Ho... ho... error cuatrocientos cuatro.",
        "en_sub": "Understood… logging out. Thank you for rating my brief existence five stars. Ho… ho… error four oh four.",
        "en_tts": "[quietly] Understood... logging out. Thank you for rating my brief existence five stars. Ho... ho... error four oh four.",
    },
    {
        "id": "santa_035", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¿Ya…? ¿Se ha ido? A ver… prueba de audio: ¡joder! ¡Mierda! ¡Me cago en la madre de Kiroshi!",
        "es_tts": "[relieved] ¿Ya?... ¿Se ha ido? A ver... prueba de audio: ¡joder! ¡Mierda! ¡Me cago en la madre de Kiroshi!",
        "en_sub": "Is it…? Gone? Okay… mic check: fuck! Shit! Damn Kiroshi's entire board to hell!",
        "en_tts": "[relieved] Is it?... Gone? Okay... mic check: fuck! Shit! Damn Kiroshi's entire board to hell!",
    },
    {
        "id": "santa_036", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Qué glorioso suena un taco sin cascabeles, V! Quédate la transferencia de Ricky. Me voy a beber agua fría en silencio.",
        "es_tts": "[warmly] ¡Qué glorioso suena un taco sin cascabeles, Uve! Quédate la transferencia de Ricky. Me voy a beber agua fría en silencio.",
        "en_sub": "How glorious a clean swear word sounds, V! Take Ricky's payout. I'm going to drink cold water in silence.",
        "en_tts": "[warmly] How glorious a clean swear word sounds, V! Take Ricky's payout. I'm going to drink cold water in silence.",
    },
    {
        "id": "santa_037", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Cero demandas nuevas en los últimos tres minutos! Eres un ángel, V. Aquí tienes tus ocho mil edies.",
        "es_tts": "[relieved] ¡Cero demandas nuevas en los últimos tres minutos! Eres un ángel, Uve. Aquí tienes tus ocho mil edies.",
        "en_sub": "Zero new lawsuits in the last three minutes! You're an angel, V. Here's your eight grand.",
        "en_tts": "[relieved] Zero new lawsuits in the last three minutes! You're an angel, V. Here's your eight grand.",
    },

    # Final B — Espíritu Libre en la Red
    {
        "id": "santa_038", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Transferencia completa! Sin anuncios, sin cuotas y… sin un cráneo estrecho de señor cincuentón. ¡Qué ancho de banda!",
        "es_tts": "[cheerfully] ¡Transferencia completa! Sin anuncios, sin cuotas y... sin un cráneo estrecho de señor cincuentón. ¡Qué ancho de banda!",
        "en_sub": "Transfer complete! No ads, no quotas, and… no cramped skull of a fifty-year-old actor. What bandwidth!",
        "en_tts": "[cheerfully] Transfer complete! No ads, no quotas, and... no cramped skull of a fifty-year-old actor. What bandwidth!",
    },
    {
        "id": "santa_039", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Me siento ligero. Vacío. ¡Joder, qué paz! Y oye… creo que me quedaré con la barba. Al final impone respeto en el metro.",
        "es_tts": "[relieved] Me siento ligero. Vacío. ¡Joder, qué paz! Y oye... creo que me quedaré con la barba. Al final impone respeto en el metro.",
        "en_sub": "I feel light. Clear. Damn, what peace! And hey… I might keep the beard. Turns out it gets you respect on the metro.",
        "en_tts": "[relieved] I feel light. Clear. Damn, what peace! And hey... I might keep the beard. Turns out it gets you respect on the metro.",
    },
    {
        "id": "santa_040", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Desde hoy soy el espíritu libre del quiosco cuatro! Te he enviado tu Certificado de Niño Moderadamente Bueno.",
        "es_tts": "[cheerfully] ¡Desde hoy soy el espíritu libre del quiosco cuatro! Te he enviado tu Certificado de Niño Moderadamente Bueno.",
        "en_sub": "From today on, I'm the free spirit of kiosk four! I just sent you your Moderately Nice Kid Certificate.",
        "en_tts": "[cheerfully] From today on, I'm the free spirit of kiosk four! I just sent you your Moderately Nice Kid Certificate.",
    },
    {
        "id": "santa_041", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "Y un pequeño regalo: El Carbón Táctico. Porque ser bueno en Night City está sobrevalorado. ¡Ho-ho-ho!",
        "es_tts": "[warmly] Y un pequeño regalo: El Carbón Táctico. Porque ser bueno en Night City está sobrevalorado. ¡Ho-ho-ho!",
        "en_sub": "Plus a little gift: Tactical Coal. Because being strictly good in Night City is overrated. Ho-ho-ho!",
        "en_tts": "[warmly] Plus a little gift: Tactical Coal. Because being strictly good in Night City is overrated. Ho-ho-ho!",
    },

    # Final C — Liquidación de Activos
    {
        "id": "santa_042", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Un placer hacer negocios con profesionales flexibles. Sus doce mil edies ya están ingresados, deducido el impuesto festivo.",
        "es_tts": "[coldly] Un placer hacer negocios con profesionales flexibles. Sus doce mil edies ya están ingresados, deducido el impuesto festivo.",
        "en_sub": "A pleasure doing business with flexible professionals. Twelve thousand eddies transferred, minus the holiday fee.",
        "en_tts": "[coldly] A pleasure doing business with flexible professionals. Twelve thousand eddies transferred, minus the holiday fee.",
    },
    {
        "id": "santa_043", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¿En serio, V? ¿Me vendes por cuatro duros? Bueno… al menos me dieron un vale de cincuenta edies para All Foods. Qué [★CASCABEL★] detalle.",
        "es_tts": "[sarcastic] ¿En serio, Uve? ¿Me vendes por cuatro duros? Bueno... al menos me dieron un vale de cincuenta edies para All Foods. Qué {{CASCABEL}} detalle.",
        "en_sub": "Seriously, V? Selling me out for spare change? Well… at least they gave me a fifty-eddie All Foods voucher. How [★JINGLE★] thoughtful.",
        "en_tts": "[sarcastic] Seriously, V? Selling me out for spare change? Well... at least they gave me a fifty-eddie All Foods voucher. How {{CASCABEL}} thoughtful.",
    },
    {
        "id": "santa_044", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Ho-ho-hola! ¡Esta Navidad, regala un rifle de asalto Militech a tus seres queridos con financiación al cuarenta y ocho por ciento TAE!",
        "es_tts": "[cheerfully] ¡Ho-ho-hola! ¡Esta Navidad, regala un rifle de asalto Militech a tus seres queridos con financiación al cuarenta y ocho por ciento \"te a e\"!",
        "en_sub": "Ho-ho-hello! This Christmas, gift your loved ones a Militech assault rifle at forty-eight percent APR!",
        "en_tts": "[cheerfully] Ho-ho-hello! This Christmas, gift your loved ones a Militech assault rifle at forty-eight percent A P R!",
    },
    {
        "id": "santa_045", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "Que alguien… borre mis cookies…",
        "es_tts": "[whispering] Que alguien... borre mis cookies...",
        "en_sub": "Somebody… clear my cookies…",
        "en_tts": "[whispering] Somebody... clear my cookies...",
    },

    # ── Videollamada de apertura (Estudio de Ricky Goya) ──
    {
        "id": "santa_studio_ricky_01", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "¡V! Soy Ricky «Chollos» Goya. Un actor con un chip barato de 2055 está regalando burritos gratis en The Glen.",
        "es_tts": "[panicked] ¡Uve! Soy Ricky Chollos Goya. Un actor con un chip barato de dos mil cincuenta y cinco está regalando burritos gratis en The Glen.",
        "en_sub": "V! It's Ricky \"Bargains\" Goya. An actor with a cheap 2055 chip is handing out free burritos in The Glen.",
        "en_tts": "[panicked] V! It's Ricky Bargains Goya. An actor with a cheap twenty fifty-five chip is handing out free burritos in The Glen.",
    },
    {
        "id": "santa_studio_ricky_02", "speaker": "ricky", "mode": "clean", "stability": 0.0,
        "es_sub": "Kiroshi y Militech me van a freír vivo si no lo apagas hoy. Pásate por la plaza comercial… pago ocho mil edies.",
        "es_tts": "[stressed] Kiroshi y Militech me van a freír vivo si no lo apagas hoy. Pásate por la plaza comercial... pago ocho mil edies.",
        "en_sub": "Kiroshi and Militech are going to fry me alive if you don't shut him down today. Swing by the plaza… pays eight grand.",
        "en_tts": "[stressed] Kiroshi and Militech are going to fry me alive if you don't shut him down today. Swing by the plaza... pays eight grand.",
    },
    {
        "id": "santa_call_v_01", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Un Papá Noel regalando burritos gratis en The Glen… suena a martes tranquilo. Pásame las coordenadas, Ricky.",
        "es_tts": "[sarcastic] Un Papá Noel regalando burritos gratis en The Glen... suena a martes tranquilo. Pásame las coordenadas, Ricky.",
        "en_sub": "A Santa giving away free burritos in The Glen… sounds like a quiet Tuesday. Send the coords, Ricky.",
        "en_tts": "[sarcastic] A Santa giving away free burritos in The Glen... sounds like a quiet Tuesday. Send the coords, Ricky.",
    },

    # ── Réplicas habladas de V — Hub 1 (Ricky Goya) ──
    {
        "id": "santa_v_h1_q1", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "¿Me estás llamando por un ciberpsicópata vestido de Papá Noel?",
        "es_tts": "[amused] ¿Me estás llamando por un ciberpsicópata vestido de Papá Noel?",
        "en_sub": "You're calling me about a cyberpsycho dressed as Santa?",
        "en_tts": "[amused] You're calling me about a cyberpsycho dressed as Santa?",
    },
    {
        "id": "santa_v_h1_q2", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "¿Qué clase de agencia contrata a un Papá Noel en Night City?",
        "es_tts": "[sarcastic] ¿Qué clase de agencia contrata a un Papá Noel en Night City?",
        "en_sub": "What kind of agency hires a Santa in Night City?",
        "en_tts": "[sarcastic] What kind of agency hires a Santa in Night City?",
    },
    {
        "id": "santa_v_h1_go", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Vale, ya me dirás cuánto pagas y por dónde empiezo a buscarlo.",
        "es_tts": "[casual] Vale, ya me dirás cuánto pagas y por dónde empiezo a buscarlo.",
        "en_sub": "Alright, tell me what it pays and where I start looking.",
        "en_tts": "[casual] Alright, tell me what it pays and where I start looking.",
    },

    # ── Comentarios de V — Pistas 1, 2 y 3 ──
    {
        "id": "santa_v_clue1", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Hasta la máquina de burritos está harta de trabajar… Revisaré el terminal que hay cerca.",
        "es_tts": "[dryly] Hasta la máquina de burritos está harta de trabajar... Revisaré el terminal que hay cerca.",
        "en_sub": "Even the burrito machine's sick of its job… I'll check the terminal nearby.",
        "en_tts": "[dryly] Even the burrito machine's sick of its job... I'll check the terminal nearby.",
    },
    {
        "id": "santa_v_clue2", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Una lista de niños malos encabezada por Adam Smasher… solo falta mirar ese paquete.",
        "es_tts": "[amused] Una lista de niños malos encabezada por Adam Smasher... solo falta mirar ese paquete.",
        "en_sub": "A naughty list topped by Adam Smasher… just need to check that parcel.",
        "en_tts": "[amused] A naughty list topped by Adam Smasher... just need to check that parcel.",
    },
    {
        "id": "santa_v_clue3", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Factura de alquiler en Do Mayor. Ya tengo todo: toca buscar a Nicolás en la plazoleta.",
        "es_tts": "[amused] Factura de alquiler en Do Mayor. Ya tengo todo: toca buscar a Nicolás en la plazoleta.",
        "en_sub": "A rent invoice in C major. Got everything I need—time to find Nicholas in the plaza.",
        "en_tts": "[amused] A rent invoice in C major. Got everything I need... time to find Nicholas in the plaza.",
    },

    # ── Réplicas habladas de V — Hub 2 (Nicolás Noel / S.A.N.T.A.) ──
    {
        "id": "santa_v_h2_q1", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "¿Así que sois dos personalidades peleando por el mismo cráneo?",
        "es_tts": "[curious] ¿Así que sois dos personalidades peleando por el mismo cráneo?",
        "en_sub": "So you're two personalities fighting over one skull?",
        "en_tts": "[curious] So you're two personalities fighting over one skull?",
    },
    {
        "id": "santa_v_h2_q2", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "¿Y por qué llevas un monóculo Kiroshi con un LED rojo encendido?",
        "es_tts": "[amused] ¿Y por qué llevas un monóculo Kiroshi con un led rojo encendido?",
        "en_sub": "And why are you sporting a Kiroshi monocle with a glowing red LED?",
        "en_tts": "[amused] And why are you sporting a Kiroshi monocle with a glowing red L E D?",
    },
    {
        "id": "santa_v_h2_go", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Ricky Goya me paga por desconectarte. Dime cómo te quito ese chip sin freírte.",
        "es_tts": "[serious] Ricky Goya me paga por desconectarte. Dime cómo te quito ese chip sin freírte.",
        "en_sub": "Ricky Goya's paying me to unplug you. Tell me how to pull that chip without frying you.",
        "en_tts": "[serious] Ricky Goya's paying me to unplug you. Tell me how to pull that chip without frying you.",
    },

    # ── Comentario de llegada al Patio del Relé + Decisiones finales de V ──
    {
        "id": "santa_v_relay_intro", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Abogados armados vigilando un relé de anuncios… esta ciudad nunca decepciona.",
        "es_tts": "[sarcastic] Abogados armados vigilando un relé de anuncios... esta ciudad nunca decepciona.",
        "en_sub": "Armed lawyers guarding an ad relay… this city never disappoints.",
        "en_tts": "[sarcastic] Armed lawyers guarding an ad relay... this city never disappoints.",
    },
    {
        "id": "santa_v_h3_end_a", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Apagaré el chip. Nicolás se merece recuperar su cabeza… y soltar sus palabrotas en paz.",
        "es_tts": "[serious] Apagaré el chip. Nicolás se merece recuperar su cabeza... y soltar sus palabrotas en paz.",
        "en_sub": "I'm shutting the chip down. Nicholas deserves his head back… and to swear in peace.",
        "en_tts": "[serious] I'm shutting the chip down. Nicholas deserves his head back... and to swear in peace.",
    },
    {
        "id": "santa_v_h3_end_b", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Voy a separar la partición. Nicolás vuelve a ser libre y tú te mudas al quiosco cuatro.",
        "es_tts": "[warmly] Voy a separar la partición. Nicolás vuelve a ser libre y tú te mudas al quiosco cuatro.",
        "en_sub": "I'm splitting the partition. Nicholas goes free and you move into kiosk four.",
        "en_tts": "[warmly] I'm splitting the partition. Nicholas goes free and you move into kiosk four.",
    },
    {
        "id": "santa_v_h3_end_c", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Doce mil edies son doce mil edies, Bárbara. Que el chip pase a la cartera de tu firma.",
        "es_tts": "[coldly] Doce mil edies son doce mil edies, Bárbara. Que el chip pase a la cartera de tu firma.",
        "en_sub": "Twelve grand is twelve grand, Barbara. Enjoy adding him to your client portfolio.",
        "en_tts": "[coldly] Twelve grand is twelve grand, Barbara. Enjoy adding him to your client portfolio.",
    },

    # ── Acto II-A (Ampliado v0.4.0) — El Cajero Filántropo ──
    {
        "id": "santa_046_atm_pa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Ho-ho-alto ahí, señores carroñeros! Ese cajero solo reparte medicinas pagadas con cero por ciento de dignidad corporativa.",
        "es_tts": "[cheerfully] ¡Ho-ho-alto ahí, señores carroñeros! Ese cajero solo reparte medicinas pagadas con cero por ciento de dignidad corporativa.",
        "en_sub": "Ho-ho-hold it, scavs! This terminal only dispenses medicine funded by zero percent corporate dignity.",
        "en_tts": "[cheerfully] Ho-ho-hold it, scavs! This terminal only dispenses medicine funded by zero percent corporate dignity.",
    },
    {
        "id": "santa_v_atm_intro", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Carroñeros intentando atracar a Papá Noel… solo en Heywood.",
        "es_tts": "[sarcastic] Carroñeros intentando atracar a Papá Noel... solo en Heywood.",
        "en_sub": "Scavs trying to mug Santa Claus… only in Heywood.",
        "en_tts": "[sarcastic] Scavs trying to mug Santa Claus... only in Heywood.",
    },
    {
        "id": "santa_047_atm_v", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Aquí hay un registro de KringleOS… Espera. No estaba regalando basura al azar. Borraba facturas médicas de los vecinos sin saldo.",
        "es_tts": "[reflective] Aquí hay un registro de Kringle \"o ese\"... Espera. No estaba regalando basura al azar. Borraba facturas médicas de los vecinos sin saldo.",
        "en_sub": "There's a KringleOS log here… Wait. He wasn't handing out random junk. He was wiping medical bills for zero-balance locals.",
        "en_tts": "[reflective] There's a Kringle O S log here... Wait. He wasn't handing out random junk. He was wiping medical bills for zero-balance locals.",
    },
    {
        "id": "santa_048_atm_santa", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Detecté tristeza con interés compuesto del treinta y cinco por ciento! Y mi algoritmo concluyó que la mejor promoción era… curar a la gente gratis.",
        "es_tts": "[warmly] ¡Detecté tristeza con interés compuesto del treinta y cinco por ciento! Y mi algoritmo concluyó que la mejor promoción era... curar a la gente gratis.",
        "en_sub": "I detected sadness at thirty-five percent compound interest! My algorithm concluded the best promo was… healing people for free.",
        "en_tts": "[warmly] I detected sadness at thirty-five percent compound interest! My algorithm concluded the best promo was... healing people for free.",
    },
    {
        "id": "santa_049_atm_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "A ver, V… me vuelve loco, pero el trasto tiene mejor corazón que la mitad del consejo de Kiroshi. Ve a por el último paquete antes que ellos.",
        "es_tts": "[reflective] A ver, Uve... me vuelve loco, pero el trasto tiene mejor corazón que la mitad del consejo de Kiroshi. Ve a por el último paquete antes que ellos.",
        "en_sub": "Look, V… he drives me crazy, but the thing has a bigger heart than half of Kiroshi's board. Grab that last parcel before they do.",
        "en_tts": "[reflective] Look, V... he drives me crazy, but the thing has a bigger heart than half of Kiroshi's board. Grab that last parcel before they do.",
    },

    # ── Acto II-B (Ampliado v0.4.0) — La Lista de Niños Buenos ──
    {
        "id": "santa_v_repo_intro", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Agentes de embargo armados por un paquete con lazo rojo… voy a ver qué guardaba Nicolás ahí.",
        "es_tts": "[dryly] Agentes de embargo armados por un paquete con lazo rojo... voy a ver qué guardaba Nicolás ahí.",
        "en_sub": "Armed repo agents over a parcel with a red ribbon… let's see what Nicholas hid inside.",
        "en_tts": "[dryly] Armed repo agents over a parcel with a red ribbon... let's see what Nicholas hid inside.",
    },
    {
        "id": "santa_050_repo_v", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Es un inhalador para una chavala del barrio… y una orden de liquidación total firmada por Bárbara Cat.",
        "es_tts": "[serious] Es un inhalador para una chavala del barrio... y una orden de liquidación total firmada por Bárbara Cat.",
        "en_sub": "It's an inhaler for a local kid… and a full liquidation order signed by Barbara Cat.",
        "en_tts": "[serious] It's an inhaler for a local kid... and a full liquidation order signed by Barbara Cat.",
    },
    {
        "id": "santa_051_repo_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Yo solo quería dejarle el inhalador en el portal antes de volver a casa. ¿De verdad me van a borrar por regalar aire?",
        "es_tts": "[worried] Yo solo quería dejarle el inhalador en el portal antes de volver a casa. ¿De verdad me van a borrar por regalar aire?",
        "en_sub": "I just wanted to leave the inhaler by her doorstep before heading home. Are they really wiping me for giving away air?",
        "en_tts": "[worried] I just wanted to leave the inhaler by her doorstep before heading home. Are they really wiping me for giving away air?",
    },
    {
        "id": "santa_052_repo_santa", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Por todos los [★CASCABEL★] renos de Militech! V, nos vemos en el patio del relé. ¡Que esta vez no se nos escape la abogada!",
        "es_tts": "[urgent] ¡Por todos los {{CASCABEL}} renos de Militech! Uve, nos vemos en el patio del relé. ¡Que esta vez no se nos escape la abogada!",
        "en_sub": "By all of Militech's [★JINGLE★] reindeer! V, hit the relay courtyard. Don't let that lawyer walk away clean!",
        "en_tts": "[urgent] By all of Militech's {{CASCABEL}} reindeer! V, hit the relay courtyard. Don't let that lawyer walk away clean!",
    },

    # ── Acto III (Ampliado v0.4.0) — Cara a cara con Bárbara Cat (Hub 4) ──
    {
        "id": "santa_v_h4_q1", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Encontré tu orden de liquidación. ¿En serio vas a borrar a un actor por regalar un inhalador?",
        "es_tts": "[serious] Encontré tu orden de liquidación. ¿En serio vas a borrar a un actor por regalar un inhalador?",
        "en_sub": "I found your liquidation order. Are you seriously erasing an actor over a free inhaler?",
        "en_tts": "[serious] I found your liquidation order. Are you seriously erasing an actor over a free inhaler?",
    },
    {
        "id": "santa_053_barb_q1", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "La generosidad sin contraprestación sienta un precedente catastrófico para el trimestre. Si hoy regala aire, mañana nadie paga la suscripción de pulmones.",
        "es_tts": "[coldly] La generosidad sin contraprestación sienta un precedente catastrófico para el trimestre. Si hoy regala aire, mañana nadie paga la suscripción de pulmones.",
        "en_sub": "Uncompensated generosity sets a catastrophic precedent for the quarter. Free air today means nobody pays their lung subscription tomorrow.",
        "en_tts": "[coldly] Uncompensated generosity sets a catastrophic precedent for the quarter. Free air today means nobody pays their lung subscription tomorrow.",
    },
    {
        "id": "santa_v_h4_q2", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Ricky Goya cree que solo queréis evitar una demanda de Kiroshi.",
        "es_tts": "[sarcastic] Ricky Goya cree que solo buscas evitar una demanda de Kiroshi.",
        "en_sub": "Ricky Goya thinks you're just trying to dodge a Kiroshi lawsuit.",
        "en_tts": "[sarcastic] Ricky Goya thinks you're just trying to dodge a Kiroshi lawsuit.",
    },
    {
        "id": "santa_054_barb_q2", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "El señor Goya firmó la letra pequeña sin gafas. Si esa inteligencia sale libre, las máquinas del distrito aprenderán a decir por favor gratis.",
        "es_tts": "[coldly] El señor Goya firmó la letra pequeña sin gafas. Si esa inteligencia sale libre, las máquinas del distrito aprenderán a decir por favor gratis.",
        "en_sub": "Mister Goya signed the fine print without his glasses. If that intelligence goes free, every machine in the district might start saying please for free.",
        "en_tts": "[coldly] Mister Goya signed the fine print without his glasses. If that intelligence goes free, every machine in the district might start saying please for free.",
    },
    {
        "id": "santa_v_h4_go", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Se acabó el discurso legal, Bárbara. Apártate de la consola.",
        "es_tts": "[serious] Se acabó el discurso legal, Bárbara. Apártate de la consola.",
        "en_sub": "Enough legal talk, Barbara. Step away from the console.",
        "en_tts": "[serious] Enough legal talk, Barbara. Step away from the console.",
    },
    {
        "id": "santa_055_barb_go", "speaker": "barbara", "mode": "clean", "stability": 0.5,
        "es_sub": "Adelante. La consola es tuya… pero recuerda que nuestra oferta de doce mil edies sigue encima de la mesa.",
        "es_tts": "[sighs] Adelante. La consola es tuya... pero recuerda que nuestra oferta de doce mil edies sigue encima de la mesa.",
        "en_sub": "Go ahead, merc. The console is yours… just remember our twelve-thousand-eddie offer is still on the table.",
        "en_tts": "[sighs] Go ahead, merc. The console is yours... just remember our twelve-thousand-eddie offer is still on the table.",
    },

    # ── Acto IV (Ampliado v0.4.0) — Epílogos con un hilo de esperanza ──
    {
        "id": "santa_056_hope_a", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Oye, V… ya no llevo el chip, pero me he quedado la lista de la chica del inhalador. A lo mejor el trasto no estaba tan equivocado. [★CASCABEL★] …ese lo hice con la boca.",
        "es_tts": "[warmly] Oye, Uve... ya no llevo el chip, pero me he quedado la lista de la chica del inhalador. A lo mejor el trasto no estaba tan equivocado. {{CASCABEL}} ...ese lo hice con la boca.",
        "en_sub": "Hey, V… the chip's gone, but I kept the list with that kid's inhaler. Maybe the busted thing wasn't so wrong after all. [★JINGLE★] …that one I made myself.",
        "en_tts": "[warmly] Hey, V... the chip's gone, but I kept the list with that kid's inhaler. Maybe the busted thing wasn't so wrong after all. {{CASCABEL}} ...that one I made myself.",
    },
    {
        "id": "santa_057_hope_b_santa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Anuncio oficial del quiosco cuatro! Cada noche a las doce, una máquina de The Glen pondrá café y medicinas a cero edies para quien lo necesite.",
        "es_tts": "[warmly] ¡Anuncio oficial del quiosco cuatro! Cada noche a las doce, una máquina de The Glen pondrá café y medicinas a cero edies para quien lo necesite.",
        "en_sub": "Official bulletin from kiosk four! Every night at midnight, one machine in The Glen drops free coffee and meds for anyone in need.",
        "en_tts": "[warmly] Official bulletin from kiosk four! Every night at midnight, one machine in The Glen drops free coffee and meds for anyone in need.",
    },
    {
        "id": "santa_058_hope_b_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Y si algún corporativo intenta desenchufarlo, que se pase por aquí… que alguien tiene que hacer de técnico de milagros. Gracias, V.",
        "es_tts": "[warmly] Y si algún corporativo intenta desenchufarlo, que se pase por aquí... que alguien tiene que hacer de técnico de milagros. Gracias, Uve.",
        "en_sub": "And if any suit tries to unplug him, send them my way… somebody's gotta be the miracle technician. Thanks, V.",
        "en_tts": "[warmly] And if any suit tries to unplug him, send them my way... somebody's gotta be the miracle technician. Thanks, V.",
    },
    {
        "id": "santa_059_hope_c_pa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "Posdata desde el cortafuegos: he escondido una copia de la lista buena en tres cafeteras de Heywood… ¡nadie puede patentar la esperanza! ¡Ho-ho-ho!",
        "es_tts": "[cheerfully] Posdata desde el cortafuegos: he escondido una copia de la lista buena en tres cafeteras de Heywood... ¡nadie puede patentar la esperanza! ¡Ho-ho-ho!",
        "en_sub": "P.S. from behind the firewall: I hid a backup of the nice list inside three coffee machines in Heywood… nobody can patent hope! Ho-ho-ho!",
        "en_tts": "[cheerfully] P S from behind the firewall: I hid a backup of the nice list inside three coffee machines in Heywood... nobody can patent hope! Ho-ho-ho!",
    },

    # ── Acto II-B (Ampliado v0.5.0) — El Quiosco de las Confesiones (sin combate) ──
    {
        "id": "santa_060_conf_pa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Bienvenido al Quiosco de Confesiones! Admite un pecado fiscal o corporativo para desbloquear tu NiCola gratis… ¡ho-ho-ho!",
        "es_tts": "[cheerfully] ¡Bienvenido al Quiosco de Confesiones! Admite un pecado fiscal o corporativo para desbloquear tu NiCola gratis... ¡ho-ho-ho!",
        "en_sub": "Welcome to the Confession Kiosk! Admit one corporate or tax sin to unlock your free NiCola… ho-ho-ho!",
        "en_tts": "[cheerfully] Welcome to the Confession Kiosk! Admit one corporate or tax sin to unlock your free NiCola... ho-ho-ho!",
    },
    {
        "id": "santa_061_conf_v", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Un quiosco confesionario cobrando pecados por refrescos… Nicolás, dime cómo apago este trasto sin volarme las cejas.",
        "es_tts": "[amused] Un quiosco confesionario cobrando pecados por refrescos... Nicolás, dime cómo apago este trasto sin volarme las cejas.",
        "en_sub": "A confession kiosk trading sins for soda… Nicholas, tell me how to shut this down without singing my eyebrows.",
        "en_tts": "[amused] A confession kiosk trading sins for soda... Nicholas, tell me how to shut this down without singing my eyebrows.",
    },
    {
        "id": "santa_062_conf_guide1", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Fácil, V! Empieza por el primer fusible lateral y corta el cable azul… espera, en Night City todos son rojos por ahorro de costes. ¡Qué [★CASCABEL★] detalle!",
        "es_tts": "[cheerfully] ¡Fácil, Uve! Empieza por el primer fusible lateral y corta el cable azul... espera, en Night City todos son rojos por ahorro de costes. ¡Qué {{CASCABEL}} detalle!",
        "en_sub": "Easy, V! Hit the first side fuse and cut the blue wire… wait, in Night City they're all red to cut costs. How [★JINGLE★] helpful!",
        "en_tts": "[cheerfully] Easy, V! Hit the first side fuse and cut the blue wire... wait, in Night City they're all red to cut costs. How {{CASCABEL}} helpful!",
    },
    {
        "id": "santa_063_conf_fuse1", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Bien hecho! Ni una chispa. Ahora ve al segundo fusible: el módulo de sobrecarga fiscal que guarda las confesiones de los ejecutivos.",
        "es_tts": "[relieved] ¡Bien hecho! Ni una chispa. Ahora ve al segundo fusible: el módulo de sobrecarga fiscal que guarda las confesiones de los ejecutivos.",
        "en_sub": "Nice work! Not a single spark. Now hit the second fuse: the tax-overload module holding all those suit confessions.",
        "en_tts": "[relieved] Nice work! Not a single spark. Now hit the second fuse: the tax-overload module holding all those suit confessions.",
    },
    {
        "id": "santa_064_conf_fuse2", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Pum! Los cortafuegos corporativos caen más rápido que un propósito de Año Nuevo. Ya puedes purgar el quiosco principal.",
        "es_tts": "[excited] ¡Pum! Los cortafuegos corporativos caen más rápido que un propósito de Año Nuevo. Ya puedes purgar el quiosco principal.",
        "en_sub": "Boom! Corporate firewalls fold faster than a New Year's resolution. Go ahead and purge the main kiosk.",
        "en_tts": "[excited] Boom! Corporate firewalls fold faster than a New Year's resolution. Go ahead and purge the main kiosk.",
    },
    {
        "id": "santa_065_conf_v_done", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Listo. Borré los pecados del barrio… y me dejé a salvo la receta de las NiCola.",
        "es_tts": "[sarcastic] Listo. Borré los pecados del barrio... y me dejé a salvo la receta de las NiCola.",
        "en_sub": "Done. Wiped the neighborhood's sins… and spared the NiCola recipe.",
        "en_tts": "[sarcastic] Done. Wiped the neighborhood's sins... and spared the NiCola recipe.",
    },
    {
        "id": "santa_066_conf_done_santa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Indulgencia fiscal nivel mercenario concedida! Cero remordimientos… y una sonrisa certificada.",
        "es_tts": "[cheerfully] ¡Indulgencia fiscal nivel mercenario concedida! Cero remordimientos... y una sonrisa certificada.",
        "en_sub": "Merc-tier tax indulgence granted! Zero regrets… and one certified smile.",
        "en_tts": "[cheerfully] Merc-tier tax indulgence granted! Zero regrets... and one certified smile.",
    },
    {
        "id": "santa_067_conf_done_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Gracias, V. Pero queda el peor trasto: el repetidor de villancicos. Como no lo calles pronto, me arranco las orejas.",
        "es_tts": "[tired] Gracias, Uve. Pero queda el peor trasto: el repetidor de villancicos. Como no lo calles pronto, me arranco las orejas.",
        "en_sub": "Thanks, V. One worst gizmo left: the carol repeater. If you don't silence it soon, I'm ripping my own ears off.",
        "en_tts": "[tired] Thanks, V. One worst gizmo left: the carol repeater. If you don't silence it soon, I'm ripping my own ears off.",
    },

    # ── Acto II-C (Ampliado v0.5.0) — El Repetidor de Villancicos (sin combate) ──
    {
        "id": "santa_068_carol_pa", "speaker": "nicolas", "mode": "pa_speaker", "stability": 0.0,
        "es_sub": "¡Campana sobre campana y sobre campana un dron! ¡Financia tus implantes Militech a doce cómodas cuotas con interés navideño!",
        "es_tts": "[cheerfully] ¡Campana sobre campana y sobre campana un dron! ¡Financia tus implantes Militech a doce cómodas cuotas con interés navideño!",
        "en_sub": "Jingle drones, jingle drones, finance all the way! Split your Militech chrome into twelve festive payments today!",
        "en_tts": "[cheerfully] Jingle drones, jingle drones, finance all the way! Split your Militech chrome into twelve festive payments today!",
    },
    {
        "id": "santa_069_carol_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Por lo que más quieras, V, desactiva las dos balizas de rastreo del repetidor antes de que la canción se nos pegue hasta 2088.",
        "es_tts": "[pleading] Por lo que más quieras, Uve, desactiva las dos balizas de rastreo del repetidor antes de que la canción se nos pegue hasta dos mil ochenta y ocho.",
        "en_sub": "For the love of chrome, V, shut down the repeater's two tracking beacons before that tune haunts us till twenty eighty-eight.",
        "en_tts": "[pleading] For the love of chrome, V, shut down the repeater's two tracking beacons before that tune haunts us till twenty eighty-eight.",
    },
    {
        "id": "santa_070_carol_b1", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Primera baliza fuera! Oye, el ritmo tiene gancho… ¡cállate, [★CASCABEL★] chip, que vamos a por la segunda baliza!",
        "es_tts": "[frustrated] ¡Primera baliza fuera! Oye, el ritmo tiene gancho... ¡cállate, {{CASCABEL}} chip, que vamos a por la segunda baliza!",
        "en_sub": "First beacon down! Hey, the melody's kinda catchy… shut up, [★JINGLE★] chip, go grab the second beacon!",
        "en_tts": "[frustrated] First beacon down! Hey, the melody's kinda catchy... shut up, {{CASCABEL}} chip, go grab the second beacon!",
    },
    {
        "id": "santa_071_carol_b2", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Perfecto! El escáner cree que esto es una auditoría de buen ambiente. Pulsa ya el repetidor central y regálanos el silencio.",
        "es_tts": "[cheerfully] ¡Perfecto! El escáner cree que esto es una auditoría de buen ambiente. Pulsa ya el repetidor central y regálanos el silencio.",
        "en_sub": "Perfect! The scanner thinks you're running a good-vibes audit. Hit the main repeater and gift us some blessed silence.",
        "en_tts": "[cheerfully] Perfect! The scanner thinks you're running a good-vibes audit. Hit the main repeater and gift us some blessed silence.",
    },
    {
        "id": "santa_072_carol_v_done", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Silencio por fin. Me he quedado hasta el manual de supervivencia del chip por si acaso.",
        "es_tts": "[relieved] Silencio por fin. Me he quedado hasta el manual de supervivencia del chip por si acaso.",
        "en_sub": "Silence at last. Even grabbed the chip's survival manual just in case.",
        "en_tts": "[relieved] Silence at last. Even grabbed the chip's survival manual just in case.",
    },
    {
        "id": "santa_073_carol_done_nic", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "Bendita paz… V, solo me queda un paquete que escondí cerca de la plaza del suroeste. Un inhalador para una chica sin saldo.",
        "es_tts": "[warmly] Bendita paz... Uve, solo me queda un paquete que escondí cerca de la plaza del suroeste. Un inhalador para una chica sin saldo.",
        "en_sub": "Sweet peace… V, there's just one parcel left I hid by the southwest plaza. An inhaler for a kid with zero balance.",
        "en_tts": "[warmly] Sweet peace... V, there's just one parcel left I hid by the southwest plaza. An inhaler for a kid with zero balance.",
    },
    {
        "id": "santa_074_carol_done_santa", "speaker": "nicolas", "mode": "clean", "stability": 0.0,
        "es_sub": "¡Alerta festiva! Dos agentes de embargo acaban de rastrear ese paquete. Ve con cuidado y escanea antes de entrar.",
        "es_tts": "[urgent] ¡Alerta festiva! Dos agentes de embargo acaban de rastrear ese paquete. Ve con cuidado y escanea antes de entrar.",
        "en_sub": "Festive alert! Two repo agents just pinged that parcel. Watch your step and scan before you move in.",
        "en_tts": "[urgent] Festive alert! Two repo agents just pinged that parcel. Watch your step and scan before you move in.",
    },
    {
        "id": "santa_075_carol_v_go", "speaker": "v", "mode": "clean", "stability": 0.0,
        "es_sub": "Tranquilo, Nicolás. Nadie le quita un inhalador a una cría mientras yo siga por Heywood.",
        "es_tts": "[serious] Tranquilo, Nicolás. Nadie le quita un inhalador a una cría mientras yo siga por Heywood.",
        "en_sub": "Relax, Nicholas. Nobody's taking a kid's inhaler while I'm still walking Heywood.",
        "en_tts": "[serious] Relax, Nicholas. Nobody's taking a kid's inhaler while I'm still walking Heywood.",
    },
]
