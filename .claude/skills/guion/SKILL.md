---
name: guion
description: Ayuda a José Carlos a crear, potenciar y revisar guiones de su canal (ensayos sobre IA, episodios con datos, videos sueltos, Shorts y sketches de comedia) con su voz, un gancho honesto, promesas que se pagan, afirmaciones respaldadas y un cierre con una sola acción, y deja el guion listo para editar (script.json del contrato T13). Úsala siempre que pida escribir, mejorar, reescribir, acortar, cronometrar o revisar un guion, libreto, escaleta, gancho, apertura, cierre, teleprompter o texto para grabar, aunque no diga «guion».
---

# Guion

Esta skill junta en un solo lugar lo que ya existía disperso: la voz del canal (AI-News-Daily), el oficio de
apertura, cierre, retención y ojos frescos (DataCollectionMov) y el formato que lee el editor de este repo. El
detalle está en `references/`; aquí va el camino. Escribe siempre en español, con su voz, y nunca inventes datos.

`$G` = `python .claude/skills/guion/scripts/guion.py` (desde la raíz del repo; sólo biblioteca estándar, sin red).

## 1. ¿Qué te pide?

| Pide | Haz |
|---|---|
| Un guion nuevo | pasos 2 a 6 |
| Mejorar o «potenciar» un guion suyo | paso 5 primero, luego solo los cambios de mayor impacto; respeta su texto |
| Revisar, cronometrar o «¿está listo?» | `$G revisar` + las dos lecturas del paso 5 |
| Un gancho, una apertura o un cierre | paso 3 o 4, siempre con dos opciones |
| Texto para teleprompter o voz | `$G locucion guion.md -o locucion.txt` |
| Dejarlo listo para editar | paso 6 |
| Trabajar un guion que salió de otro repo | `$G importar` (ver abajo) y luego paso 5 |

Elige el formato (`ensayo`, `datos`, `suelto`, `short`, `intro`, `sketch`) con `references/formatos.md`. Ahí también está lo
que **no** es de esta skill: los guiones docentes del curso se quedan en mvp-ds-course, y un episodio de datos no
se redacta antes de su aprobación científica. Pregunta solo lo que cambia el guion: ¿para quién?, ¿cuánto dura?,
¿qué tiene que poder hacer o entender el público al final?

## 2. Material antes que prosa

1. Una **pregunta** y una **promesa** que el video pueda cumplir. Escríbelas en el encabezado de `guion.md`.
2. Las **afirmaciones** con fuente y límites en «## Afirmaciones». Una cifra, revelación o cita sin afirmación
   respaldada no entra. Si falta un dato, dilo y déjalo como pregunta; no lo completes de memoria.
3. El **lenguaje del tema**: expresiones de las fuentes primarias, con su fuente, separando quién habla de quién
   describe (`references/oficio.md` §1).
4. Si hay varias tramas posibles, presenta **preguntas rivales** de motivos distintos y deja que él elija.

## 3. Escribir

Empieza con `$G plantilla --formato ensayo > guion.md` (formato en `references/plantilla.md`). Cada escena lleva
su intención (`apertura`, `seccion`, `cifra`, `explicacion`, `definicion`, `revelacion`, `cita`, `profundidad`,
`cierre`): de eso depende qué efecto elige después `combinar-efectos`, así que márcala con cuidado (una cita
anunciada «como dijo…» se edita distinto que una que va primero).

- **Apertura primero, dos opciones** (escena que ya pasa / imagen que hace visible la tensión). Que en 30 a 60 s se
  entienda qué pasa, qué se quiere averiguar y qué se gana. La apuesta antes que la revelación.
- **Movimiento, no tesis + ejemplos:** evidencia fuerte pronto, una revelación que cambie la lectura, una
  complicación y un giro. Si la conclusión se adivina en el minuto 2, el arco está plano.
- Un **motivo** que vuelva 2 a 4 veces cambiando de sentido, una **escena concreta** y analogías con su límite.
- **Voz** de `references/voz.md`: claridad antes que jerga, frases de largo distinto, sin voseo, sin frases de
  plástico, sin pronunciar el esqueleto, sin recuerdos inventados.

## 4. Cerrar

Contesta la pregunta inicial con palabras comunes, regresa a la imagen del inicio en lugar de explicarla y deja
**una sola acción** (`> cta:`) ligada a lo descubierto, con destino que exista. Si cambias el cierre, revisa que el
gancho cuente la misma historia.

## 5. Revisar y potenciar

1. **Reglas fijas (gratis):** `$G revisar guion.md`. Cronometra cada escena, revisa promesas abiertas y pagadas,
   afirmaciones, CTA, voseo, frases de plástico, jerga sin explicar, frases demasiado largas, ritmo parejo y tramos
   largos sin cambio. Salida 0 = GO, 2 = REVISAR. Con un sketch pegado de Drive revisa tiempos por bloque, reparto
   y remate. Las reglas dicen dónde mirar, no si el guion es bueno.
2. **Retención y ojos frescos** (`references/oficio.md` §5): dos lecturas separadas por alguien que no escribió el
   texto. Si las haces con agentes, lanza uno nuevo por lectura y dale solo la audiencia, la locución y lo que se
   verá, nunca la investigación ni la otra revisión. Di siempre que es una simulación, no audiencia medida.
3. **Potenciar** = 3 a 5 cambios de mayor impacto, cada uno con la línea exacta, por qué y el arreglo propuesto.
   Prioriza: gancho que no se entiende sin contexto, promesa sin pago, giro ausente, CTA vago, jerga, tramos que
   se pueden mover sin que pase nada. Conserva lo que ya funciona y su manera de decir las cosas; no reescribas
   todo el guion para que suene a ti.

## Guiones que vienen de otros repos

`$G importar ORIGEN -o guion.md` convierte a este formato, sin perder escenas, afirmaciones ni tiempos:

| Origen | Qué entiende |
|---|---|
| `script.json` del contrato T13 (DataCollectionMov T10, AI-News-Daily T12) | todo: escenas, intenciones, claims, gráficos, cues |
| `scripts/AAAA-MM-DD/script_sections.json` de AI-News-Daily | secciones y su tipo, claims del `episode_plan.json`, visual y CTA de `production_script.md` |
| `site/casos/N-N/voz/indice.json` de mvp-ds-course | líneas de la intro; cada «Toca…» abre un tramo |
| texto o Markdown suelto (`--formato`) | un párrafo por escena |

Un sketch no se importa: `revisar` lo lee tal cual. Para pedirle el trabajo a otro modelo (por ejemplo el OpenAI que
usa AI-News-Daily), `$G prompt guion.md --tarea potenciar|revisar|apertura` arma el mismo pedido con la skill;
`--sin-skill` da la versión de control para comparar a ciegas.

## 6. Dejarlo listo para editar

```bash
$G exportar guion.md -o paquete/script.json      # contrato común T13 1.0.0, validado con contrato_v1
```

Ese `script.json` es el mismo formato que exportan DataCollectionMov (T10) y AI-News-Daily (T12), y el que lee el
camino A de la skill `editar-video` (`contrato_t13` → `alinear` con la grabación → `intencion` → plan). Los tiempos
son estimados por la velocidad del guion; los reales salen de alinear el primer corte. Una afirmación en borrador
se exporta, pero `contrato_t13` en modo edit la rechaza hasta que esté verificada. Para los medios hace falta su
`media.json` (T12), que esta skill no hace.

## En otros repos

Esta carpeta es la fuente de verdad. AI-News-Daily, DataCollectionMov y mvp-ds-course llevan una copia con
`ORIGEN.md`; se actualizan con `python .claude/skills/guion/scripts/copiar.py ../OTRO_REPO` y se revisan con
`--revisar`. Si estás en uno de esos repos, sus reglas propias mandan sobre esta skill (gates científicos,
continuidad del curso, jueces del escritor automático) y su `editorial/voice_profile.md`, si existe, manda sobre
`references/voz.md`.

## Al entregar

Entrega el guion completo en `guion.md` (fuera del repo si es un episodio real; el repo solo guarda ejemplos
inventados), el resultado de `revisar` y, si hubo lecturas, su GO / REVISAR con los cambios. Di qué no pudiste
comprobar (una fuente, la velocidad real de su voz). Nada de esto publica nada.
