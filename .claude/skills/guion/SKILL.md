---
name: guion
description: Ayuda a José Carlos a crear, potenciar y revisar guiones de su canal (ensayos sobre IA, episodios con datos, videos sueltos, Shorts e intros del curso) con su voz, una apertura con historia que se queda abierta, un cierre que la resuelve y da respuestas, afirmaciones respaldadas y una sola acción que intrigue, y deja el guion listo para editar (script.json del contrato T13). Úsala siempre que pida escribir, mejorar, reescribir, acortar, cronometrar o revisar un guion, libreto, escaleta, gancho, apertura, cierre, teleprompter o texto para grabar, aunque no diga «guion».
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
| Revisar, cronometrar o «¿está listo?» | `$G revisar`, `$G auditar guion.md`, `$G curva guion.md` y `$G orden guion.md` (paso 5) |
| Un episodio de datos | primero el mapa de capítulos (skill `capitulos` de DataCollectionMov); luego pasos 3 a 6 y `$G mapa` |
| Comprobar las respuestas a sus preguntas | `$G auditar preguntas.md` (paso 2, punto 5) |
| Un gancho, una apertura o un cierre | paso 3 o 4, con dos o tres opciones; `$G prompt --tarea apertura\|cierre` |
| Texto para teleprompter o voz | `$G locucion guion.md -o locucion.txt` |
| Dejarlo listo para editar | paso 6 |
| Trabajar un guion que salió de otro repo | `$G importar` (ver abajo) y luego paso 5 |

Elige el formato (`ensayo`, `datos`, `suelto`, `short`, `intro`) con `references/formatos.md`. Ahí también está lo
que **no** es de esta skill: sus sketches de comedia son un trabajo aparte, los guiones docentes del curso se quedan
en mvp-ds-course, y un episodio de datos no se redacta antes de su aprobación científica. **Un episodio de datos parte
del mapa de capítulos** que arma la skill `capitulos` de DataCollectionMov (`escaleta.md` ya lo trae en
«## Mapa de capítulos»): cada capítulo con su id, la pregunta que hereda de un resultado anterior, su resultado y el
tiempo para mirarlo. `revisar` no deja pasar un guion `datos` sin ese mapa. Pregunta solo lo que cambia el guion: ¿para quién?, ¿cuánto dura?,
¿qué tiene que poder hacer o entender el público al final?

## 2. Material antes que prosa

1. Una **pregunta** y una **promesa** que el video pueda cumplir. Escríbelas en el encabezado de `guion.md`.
2. Las **afirmaciones** con fuente y límites en «## Afirmaciones». Una cifra, revelación o cita sin afirmación
   respaldada no entra. Si falta un dato, dilo y déjalo como pregunta; no lo completes de memoria.
3. El **lenguaje del tema**: expresiones de las fuentes primarias, con su fuente, separando quién habla de quién
   describe (`references/oficio.md` §1).
4. Si hay varias tramas posibles, presenta **preguntas rivales** de motivos distintos y deja que él elija.
5. **Auditoría de evidencia, pregunta por pregunta, antes de escribir** (`references/auditoria.md`): para cada
   pregunta interesante, la respuesta en una frase, las afirmaciones que la sostienen (fuente, estado, lo que no
   prueban), lo que no se pudo comprobar y contra qué revisarlo, y lo que él aprendió al buscarlo. Empieza con
   `$G plantilla --formato auditoria > preguntas.md` y revísala con `$G auditar preguntas.md`. Es la parte de la
   revisión que él valoró (ronda a ciegas del 23 dic) y le sirve también para aprender, no solo para el video.

## 3. Escribir

Empieza con `$G plantilla --formato ensayo > guion.md` (formato en `references/plantilla.md`). Cada escena lleva
su intención (`apertura`, `seccion`, `cifra`, `explicacion`, `definicion`, `revelacion`, `cita`, `profundidad`,
`cierre`): de eso depende qué efecto elige después `combinar-efectos`, así que márcala con cuidado (una cita
anunciada «como dijo…» se edita distinto que una que va primero).

- **Apertura primero, varias opciones.** La que más le gusta: una **historia con personas con nombre** que tienen
  que decidir entre opciones que tiran a lados distintos (el general quiere rapidez, el comandante prudencia, el
  amigo un atajo), contada hasta el momento de decidir y **dejada sin resolver**; luego el puente a la decisión de
  hoy. La historia tiene que ser el mismo problema del video, y el puente no presenta personajes nuevos: le habla
  al espectador. No arranques con «Imagina» y usa palabras de plática (`references/oficio.md` §2).
  Que en 30 a 60 s se entienda qué pasa, qué se quiere averiguar y qué se gana.
- **Movimiento, no tesis + ejemplos:** evidencia fuerte pronto, una revelación que cambie la lectura, una
  complicación y un giro. Si la conclusión se adivina en el minuto 2, el arco está plano.
- Un **motivo** que vuelva 2 a 4 veces cambiando de sentido, una **escena concreta** y analogías con su límite.
- **Voz** de `references/voz.md`: claridad antes que jerga, frases de largo distinto, sin voseo, sin frases de
  plástico, sin pronunciar el esqueleto, sin recuerdos inventados.
- **Di de qué depende cada escena** que necesita algo anterior: `> depende: c1, lectura` (una afirmación, un
  `> id:` fijo o un capítulo). Sin eso la revisión no ve el orden: barajar las escenas daba el mismo GO.
- **Tres relojes, no uno:** la voz, lo que el público mira sin voz (`> observar: 6`) y los silencios (`> pausa: 1`).
  Si el episodio dura 12 min y la voz 8:30, los otros 3:30 son para mirar resultados; no los rellenes con texto.

## 4. Cerrar

**Un cierre cierra la trama, sin abrir más preguntas ni masticarle la lección al espectador.** Primero resuelve la
historia de la apertura (qué le pasó a la persona y a qué costo: «Ubaldo Rubio no volvió a competir. Ganó la carrera,
pero…»), con un desenlace que tenga sentido para ese personaje; luego tu postura en primera persona («Al final, yo
creo que…») y, si acaso, una sola pregunta que lo deje pensando. La acción final (`> cta:`)
sale de la historia y deja una duda que dé ganas de comentar; «si te sirvió, suscríbete y cuéntame en los
comentarios» le suena formal y básico. Si cambias el cierre, revisa que la apertura cuente la misma historia.

## 5. Revisar y potenciar

1. **Reglas fijas (gratis):** `$G revisar guion.md`. Cronometra cada escena, revisa promesas abiertas y pagadas,
   afirmaciones, CTA, voseo, frases de plástico, jerga sin explicar, frases demasiado largas, ritmo parejo y tramos
   largos sin cambio, aperturas que arrancan con «Imagina», cierres con varias preguntas o que no vuelven a la
   historia, y CTA de fórmula. Salida 0 = GO, 2 = REVISAR. Las reglas dicen dónde mirar, no si el guion es bueno.
2. **Evidencia del borrador:** `$G auditar guion.md` dice qué cifra no tiene afirmación que la respalde, qué
   escena usa un dato de una afirmación que no cita, y qué afirmación no tiene fuente, límites o no se usa.
3. **Curva dramática** (`references/oficio.md` §7): en un guion él espera chisme, drama, altos y bajos; en un ensayo
   no. `$G curva guion.md` dibuja un nivel de 1 a 5 por escena con reglas fijas y avisa de tramos planos, escenas
   que suenan a ensayo y minutos sin un momento alto. La lectura de verdad es de alguien que no escribió el texto:
   él, otra persona o un agente nuevo con `$G prompt guion.md --tarea curva`. Esto reemplaza a la revisión general
   del guion terminado, que en la ronda a ciegas no le sirvió (todas sacaron 3).
4. **Orden y mapa:** `$G orden guion.md` baraja las escenas centrales y quita una por una: dice cuántos órdenes
   respetan dependencias y promesas, qué pares se pueden intercambiar sin romper nada y qué se queda sin sustento si
   quitas cada escena. «CIEGO» quiere decir que la revisión acepta cualquier orden: faltan `> depende:` o el mapa.
   En un episodio de datos, `$G mapa guion.md --mapa arquitectura.json` es el control después de redactar: el
   guion respeta las dependencias del mapa, cada capítulo paga su pregunta con su afirmación, un resultado pendiente
   no se presenta como hallazgo, cada resultado tiene su tiempo para mirarlo y la voz no se come ese tiempo. También
   avisa si alguien editó el mapa pegado para que pase. **Un GO es técnico: no es aprobación editorial ni científica.**
5. **Potenciar** = 3 a 5 cambios de mayor impacto, cada uno con la línea exacta, por qué y el arreglo propuesto.
   Prioriza: gancho que no se entiende sin contexto, promesa sin pago, giro ausente, CTA vago, jerga, tramos que
   se pueden mover sin que pase nada. Conserva lo que ya funciona y su manera de decir las cosas; no reescribas
   todo el guion para que suene a ti.

## Guiones que vienen de otros repos

`$G importar ORIGEN -o guion.md` convierte a este formato, sin perder escenas, afirmaciones ni tiempos:

| Origen | Qué entiende |
|---|---|
| `script.json` del contrato T13 (DataCollectionMov T10, AI-News-Daily T12) | todo: escenas, intenciones, claims, gráficos, cues |
| `scripts/AAAA-MM-DD/script_sections.json` de AI-News-Daily | secciones y su tipo; del `episode_plan.json`, claims, pregunta central, tesis y pregunta final; visual y CTA de `production_script.md` |
| `site/casos/N-N/voz/indice.json` de mvp-ds-course | líneas de la intro; cada «Toca…» abre un tramo |
| texto o Markdown suelto (`--formato`) | un párrafo por escena |

**Qué modelo usar si no eres tú.** En la ronda a ciegas del 23 dic 2026 (5 partes del guion, él calificó):
GPT-6.1 Terra con razonamiento medio empató en promedio con GPT-6.2 Sol (3.6 de 5) a la mitad del costo, y ganó
dos de las cinco pruebas. Subirle el razonamiento a alto no mejoró nada, y GPT-6.3 Astra con razonamiento bajo
costó siete veces más y sacó el promedio más bajo (3.4). gpt-5.4-nano y gpt-5.4-mini quedaron muy por debajo en la
primera ronda. Claude con esta skill sacó 4.0. Es una sola persona y cinco textos: tómalo como punto de partida.

Para pedirle el trabajo a otro modelo (por ejemplo el OpenAI que usa AI-News-Daily),
`$G prompt guion.md --tarea potenciar|revisar|apertura|cierre` arma el mismo pedido con la skill;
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
