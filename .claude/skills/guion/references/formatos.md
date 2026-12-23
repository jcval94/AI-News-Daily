# Formatos de guion del canal (y lo que no es de esta skill)

| Formato | Dónde nace hoy | Qué cambia |
|---|---|---|
| `ensayo` · ensayo sobre IA, 7 a 20 min | a mano, o el escritor automático de AI-News-Daily | La noticia es evidencia, no la estructura. Voz completa de `voz.md`. |
| `datos` · episodio de descubrimiento con datos | DataCollectionMov (`discovery_labs/episodes/`) | La investigación manda: ver abajo. |
| `suelto` · video del canal sin investigación | a mano | Mismo oficio, sin afirmaciones de datos o con pocas. |
| `short` · vertical de menos de 1 min | a mano o recortado de un episodio | Gancho escrito 2 a 3 s, una sola idea, sin cierre largo. |
| `intro` · intro cinematográfica de un caso del curso | mvp-ds-course (`site/casos/*/voz/indice.json`) | Pocas líneas, interacción («Toca…»), termina en la pregunta del caso; sin CTA. |

## Ensayo sobre IA

- Si el guion lo produjo el pipeline de AI-News-Daily (`pipeline.run_hardened`, cuatro jueces y reparación), **no
  lo reescribas aquí**: ese repo ya tiene sus propios jueces y su memoria narrativa. Esta skill sirve para revisarlo
  con `guion.py revisar` después de pasarlo a `guion.md`, o para escribir a mano un ensayo fuera del pipeline.
- Por defecto 1 o 2 piezas de evidencia fuertes; una tercera solo si añade un mecanismo, contraejemplo o
  consecuencia distinta.
- Apertura: mejor una historia con personas con nombre y una decisión que se queda abierta (`oficio.md` §2).
- Cierre: resuelve esa historia, da la respuesta en primera persona y deja a lo mucho una pregunta; la acción sale de
  la historia (`oficio.md` §4). El `discourse_profile.md` de AI-News-Daily todavía pide «una pregunta reflexiva» y
  un CTA del tipo «si esta charla te sirvió, suscríbete»: allá manda ese archivo hasta que él lo cambie.

## Episodio con datos (AI Discovery Labs)

- **No se redacta el guion formal antes de la aprobación científica** del episodio (RESEARCH_APPROVED en su
  expediente). Antes solo se anotan momentos fuertes con su evidencia.
- **El guion parte del mapa de capítulos** de la skill `capitulos` (DataCollectionMov,
  `discovery_labs/shared/methodology/capitulos/`): pégalo tal cual de su `escaleta.md`. Cada escena dice su
  `> capitulo:`. Sin mapa, `revisar` bloquea; después de redactar, `guion.py mapa` comprueba que el guion lo respetó.
- Las afirmaciones vienen del registro de claims del episodio; no las escribas de nuevo. Una afirmación en borrador
  no pasa a edición.
- El exportador oficial de ese repo (T10, `story/VIDEO_EXPORT.md`) sigue siendo el camino para episodios aprobados.
  `guion.py exportar` produce el mismo contrato (T13 1.0.0) para guiones escritos aquí.

## Short

- Primera escena `apertura` con `> frase:` = el gancho que se lee en grande, sin subtítulos, 2 a 3 s.
- Una sola idea con su prueba. El CTA es opcional (`revisar` no lo exige en `short`).
- Para recortar un Short de un episodio largo existe `recetas.entrega.short_desde_horizontal`.

## Intro de caso del curso

- Se lee con voz sintética, pausada (velocidad ≈2.2 palabras/s). Cada línea es una toma; las órdenes «Toca…» son
  la interacción del alumno y no cuentan como frases repetidas.
- La escena y la animación viven en el motor del sitio (skill `tads-intro-cinematica-8bits` de su cuenta); aquí solo
  se revisa y potencia la locución: escena concreta primero, una tensión y una pregunta final que el caso pueda
  contestar. Cifras y fechas, con su fuente en el caso.

## Lo que no es de esta skill

- **Sketches de comedia** («Episodio N» en Drive): son un trabajo aparte (lo pidió así el 23 dic 2026). Esta skill no
  los revisa ni los reescribe.
- **Guiones docentes del curso** (`mvp-ds-course/docs/GUION_CLASES_*.md`) y sus skills (`live-teaching-pack-builder`,
  `course-narrative-architect`, `narrative-continuity-reviewer`): tienen su propio formato, audiencia y reglas de
  continuidad. Esta skill puede prestar el oficio (apertura, cierre, ojos frescos) si él lo pide, pero el guion se
  queda en ese repo.
- **Casos narrativos del curso** (cápsula `corporate-data-narrative-lab`, copiada en `mvp-ds-course` y en el repo
  `narrative`): son casos escritos para leer, no locución.
- **Análisis de otros canales** (`ytb_history`: ganchos y paquetes creativos sacados de transcripciones) y **ADN
  narrativo** (`ADNarrativa`): sirven como insumo de ideas. Nunca copies la redacción de otro creador.
