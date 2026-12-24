# El oficio del guion

Juntado de las skills de **jcval94/DataCollectionMov** (`discovery_labs/shared/skills/`: video-opening,
video-ending, video-retention-review, fresh-eyes-audience, lenguaje-de-los-datos, primer-espectador; commit 4255fff,
22 dic 2026) y de la dramaturgia de `editorial/discourse_profile.md` de AI-News-Daily. Allá siguen con sus reglas
propias de investigación (gates científicos, aprobaciones); aquí queda lo que sirve para cualquier guion del canal.

## 0. Empaque: título y miniatura (YouTube)

Él no quiere ensayos ni tesis; quiere un video llamativo (24 dic 2026). En YouTube la gente decide con el título y la
miniatura si hace clic, y en los primeros segundos si se queda. Por eso el empaque se escribe **antes** que el guion
y la apertura se escribe para cumplirlo.

- **Título:** menos de 60 caracteres (en el celular se corta), una pregunta concreta en la cabeza de quien lo lee,
  palabras de plática. Funciona con un conflicto («Las pruebas pasaron. La pregunta no.»), una persona y su apuesta,
  una cifra que choca con lo que uno cree, o dos cosas verdaderas que parecen incompatibles. Nada de «no vas a creer»,
  mayúsculas de grito ni promesas que el video no paga.
- **Miniatura:** una sola imagen que se entiende en un vistazo (una cara con una emoción, un objeto, un contraste) y
  un texto de 1 a 4 palabras que **no repite el título**: agrega la emoción, la cifra o la pregunta.
- **Título, miniatura y apertura cuentan lo mismo.** Quien hizo clic tiene que ver en los primeros 30 s que el video
  va a cumplir. Si la apertura cuenta otra cosa, se van aunque el video sea bueno.
- Propón 3 a 5 pares y deja que él elija (`guion.py prompt guion.md --tarea empaque`). Él decide; un agente no
  mide clics.

## 1. Antes de escribir

- **Una pregunta y una promesa** que la evidencia pueda cumplir. Si el video solo muestra un boceto o un piloto,
  dilo primero; no prometas una demostración que no existe.
- **Las afirmaciones van primero que la prosa.** Cada cifra, revelación o cita tiene su afirmación con fuente y
  límites en «## Afirmaciones». Sin respaldo no hay cifra: queda como pregunta o se quita. Nunca inventes fechas,
  precios, citas, personas ni resultados.
- **El lenguaje del tema.** De las fuentes primarias saca verbos, herramientas, rituales, humor y formas de resolver
  problemas de quien protagoniza el tema. Separa quién habla de quién describe. Guarda la fuente de cada expresión;
  no reconstruyas citas de memoria. Una columna de tabla no es la voz del protagonista. Quita adornos que servirían
  en cualquier tema.
- **Preguntas rivales antes de elegir trama.** Propón caminos desde motivos distintos (misterio, predicción, reto,
  recorrido, anomalía, voz). Si todos dependen del mismo objeto o tesis, no son caminos distintos. Él elige; acepta
  «ninguna».

## 2. La apertura (se diseña antes que el resto y se ajusta al final)

1. Escribe **dos o tres aperturas** distintas. La que él prefiere (ronda a ciegas del 23 dic 2026, su ejemplo):

   > En 1843 un soldado recibió la orden de llevar provisiones a la unidad 2. Su general quería que llegaran cuanto
   > antes. Su comandante, que conocía el terreno, le dijo que más valía llegar unas horas tarde que no llegar. Y su
   > amigo le habló de un viejo atajo: muchas horas antes y sin enemigos, pero fácil perderse. El soldado tuvo que
   > decidir… (se deja abierto y se resuelve al final). Hoy nuestras decisiones son más triviales: ir a un
   > restaurante…

   Lo que la hace funcionar: **personas con nombre** (también en escenas de hoy: Ana, Luis, no «una persona»), un
   **dilema con consejos que tiran a lados distintos**, el corte justo **antes de la decisión** y el **puente** a la
   decisión pequeña de hoy que tiene la misma forma. Mejor si la historia es real y tiene fuente (el reflejo histórico
   del episodio sirve); si es inventada, dilo con naturalidad («esta historia es inventada, pero…»), nunca la
   disfraces de hecho. **No arranques con «Imagina»**: en la ronda todas las versiones lo hicieron y le pareció
   predecible y sin trama. Tampoco abras con currículum, siglas, tesis ni una negación que obligue a descifrar.

   Lo que aprendimos en la segunda ronda (23 dic 2026):
   - **La historia tiene que ser el mismo problema, no un adorno.** Ganó la que *es* el tema (un relevo de 4x100: dos
     personas que saben hacer su parte y una entrega). Las pasarelas del Hyatt, aunque reales y con fuente, se
     sintieron desconectadas de lo que se decía después.
   - **El puente no presenta otro reparto.** Pasar del cabo o del corredor a «Ana, Luis y Marta» se sintió como
     empezar otro tema. El puente dice en una o dos frases qué tiene en común la historia con la decisión de hoy,
     hablándole al espectador («a ti te pasa…», «a nosotros…»); si hace falta una escena nueva con nombres, va más
     adelante, no pegada a la historia.
   - **Palabras de plática, no de novela:** nada de términos de época o poco comunes («ensilla el caballo»). Si él no
     la diría al platicar, cámbiala.

   Y en la tercera ronda (23 dic 2026) ganó una historia real: Wiles anuncia que demostró el teorema de Fermat y
   meses después un revisor le hace la pregunta que no puede contestar. Su nota: **cambia la anécdota escolar genérica
   por un conflicto real y deja una tensión sostenida; hacia allá hay que apuntar.** Las cuatro versiones que abrían
   con «Esta historia es inventada, pero…» y una maestra con su alumno se sintieron genéricas. Busca primero un caso
   real y verificable donde el conflicto sea el mismo del video; inventa solo si no hay ninguno.
2. **La primera frase ya es la historia.** Sin «hola», «bienvenidos», «en este video», «hoy vamos a» ni presentarte:
   una persona con nombre en una situación, en menos de 20 palabras («Viernes, dos de la mañana: Lucía ve diez
   errores marcados en verde.»). Los saludos y la suscripción, si van, van después.
3. Elige la que mejor deja claro, en 30 a 60 s, qué pasa, qué quiere averiguar el público y qué gana si se queda.
   Escribe plano inicial, locución y dos desenlaces posibles de la apuesta. **La apuesta va antes de la revelación.**
4. Anota dónde se paga cada promesa (`> abre:` / `> paga:`) y qué imagen puede regresar en el cierre.

Intriga extrema pero honesta: una historia que se corta antes de la decisión, escena sin explicación inmediata,
afirmación contraintuitiva, detalle histórico raro y verdadero, imagen cotidiana que cambiará de sentido, salto en el
tiempo, dos hechos verdaderos que parecen incompatibles. Prohibido «no vas a creer…», falsa urgencia o cliffhangers
vacíos. Una escena hipotética se anuncia, pero de otra forma que «imagina» («pongamos que», «esta historia es
inventada, pero…»).

**Radiografía de los primeros 25 s:** alguien sin contexto dice qué vio, qué está en juego y qué espera. Si espera
algo que el video no va a mostrar, la apertura no pasa. Debe funcionar también solo con audio.

## 3. El cuerpo: movimiento, no tesis + ejemplos

Gramática (no plantilla): alguien en problemas → qué está en juego → lo que todos creen (la lectura fácil, contada
como lo que alguien pensó) → prueba fuerte pronto → «pero entonces…» (revelación, chisme) → complicación → giro (el
problema era otro) → lo que ahora sabemos → qué le pasó a la persona del inicio. No hay tesis que defender: hay una
historia que se mueve y una idea que el público descubre en el camino.

- **Re-ganchos:** no más de 60 a 90 s sin algo que reactive la atención (una revelación, una cifra que sorprende,
  una cita, una pregunta nueva con `> abre:` que se paga después, otra persona, otro lugar). Una promesa abierta es
  una razón para no irse; una explicación larga es una razón para irse.
- **Cambios de patrón:** si tres escenas seguidas tienen la misma forma (voz sobre b-roll explicando), la cuarta
  rompe: un gráfico que se mira en silencio (`> observar:`), una cita, una pregunta directa al espectador.

- Si se puede adivinar la conclusión exacta en el minuto 2, el arco está plano.
- Al menos un movimiento del tipo «hasta aquí pensaba que el problema era X; viendo esto, creo que es Y» (sin
  repetir la frase literal).
- **Motivo recurrente:** una imagen o frase que vuelve 2 a 4 veces y cambia de sentido (`> motivo:`).
- **Una escena concreta** por episodio, real o claramente hipotética, para que la idea se vea.
- **Analogías:** busca una experiencia cotidiana con la misma estructura; breve, que permita volver a la precisión
  y que reconozca su límite.
- **Ritmo:** alterna idea → escena → reflexión → evidencia → giro. Deja respiros. No repitas «pregunta incómoda →
  explicación → mini conclusión». Si puedes mover un bloque sin que pase nada, únelo, adelanta su consecuencia o
  quítalo.
- Con datos: siempre n/N junto al porcentaje; un nulo se muestra con su intervalo y lo que todavía no se distingue;
  hechos cercanos en el tiempo no prueban causa.
- **Cifras al oído** (la versión que más le gustó en la tercera ronda): pocas cifras y una por frase, cada una con una
  traducción simple («de casi siempre a casi nunca»), la cifra exacta en pantalla, una sola analogía y una línea
  clara de lo que el estudio no prueba. **El público tiene criterio:** quita las frases que le explican lo que ya
  entendió («si marcáramos en verde cada intento que salió bien…»).

## 4. El cierre: cierra la trama, no le resuelve todo al espectador

En la primera ronda los cierres abrían más preguntas; en la segunda, uno se pasó al otro lado y le daba al espectador
la lección masticada. Lo que él quiere está en medio: **una cosa es cerrar la trama del inicio y otra darle la
respuesta directa al espectador; se vale dejarlo pensar.**

1. **Resuelve la historia de la apertura** primero, con su costo. Su ejemplo: «Ubaldo Rubio no volvió a competir.
   Ganó la carrera, pero a un costo irreparable…». El desenlace tiene que tener sentido en el mundo del personaje:
   «el soldado nunca volvió a hacerle caso a otra voz» no funciona, porque obedecer es su oficio. Que la apertura se
   vea distinta en retrospectiva.
   - **No abras otra incógnita al cerrar.** Ganó el cierre que no dejaba pendiente «¿y qué calificación le
     pusieron?».
   - **Si la historia es tuya, termínala.** «No sé qué hizo después» en una historia que tú inventaste suena a hueco;
     dale un final. Y no repitas «esta historia es inventada» en el cierre: si había que decirlo, ya se dijo al inicio.
2. **Tu postura en primera persona**, en palabras comunes: «Al final, yo creo que…» le suena suyo. Es una opinión,
   no la moraleja completa: deja espacio para que el espectador saque la suya. No recites todo ni metas pruebas
   nuevas.
3. **A lo mucho una pregunta.** Una lista de preguntas («¿qué hizo?, ¿con qué autoridad?, ¿quién puede
   detenerlo?…») es lo contrario de un cierre.
4. **Una sola acción** (`> cta:`) que salga de la historia y deje una duda que dé ganas de comentar («¿tú qué camino
   habrías tomado?»), con destino que exista. «Si este video te sirvió, suscríbete y cuéntame en los comentarios» le
   suena básico y formal. Luego una frase o plano limpio que se recuerde.

Si gancho y cierre cuentan historias distintas, ajústalos juntos y repite las dos lecturas en los tramos cambiados.

## 5. Dos lecturas independientes (después de tener el guion completo)

Hazlas con alguien que **no escribió** el texto: él, otra persona o un agente nuevo al que solo le das la audiencia,
la locución y lo que se verá. Un agente vale como simulación de lectura, no como audiencia real; nunca digas que se
midió al público.

**Retención** (por versión, GO / REVISAR y 3 a 5 cambios de mayor impacto):
- Cronometra el primer minuto con la velocidad declarada. ¿Plantea situación, pregunta verificable y razón para quedarse?
- En cada bloque: qué se pregunta, qué se ve, qué cambia y dónde podría perderse. Cita la línea y propone el arreglo.
- Dos momentos memorables con prueba (imagen o evidencia y consecuencia). Rechaza falsa sorpresa y cliché.
- Jerga, carga de nombres y números, pronunciación, transiciones.
- Bloquean el envío: promesa central engañosa o sin pago, tramo indispensable incomprensible al oírlo, ausencia de
  giro sustentado, CTA ausente o con destino que no existe, visual clave sin señalar. No se promedian.

**Ojos frescos** (una sola lectura, sin la investigación ni la revisión de retención):
- ¿Qué creí que me iban a mostrar en el primer minuto? ¿Qué mostró? ¿Qué no logró demostrar?
- ¿Dónde me perdí primero? Frase exacta, la interpretación equivocada posible y qué escena lo resolvería.
- ¿Qué momento le contaría a otra persona? ¿Cuál solo quiso sorprenderme? ¿Qué quitaría?
- ¿Qué acción me pidieron, dónde la hago y qué gano?
- Entrega: memoria en 2 frases, 2 o 3 fricciones con cita, 1 o 2 momentos memorables, veredicto del CTA, GO / REVISAR.

El autor resuelve los bloqueos, conserva los aciertos y devuelve solo las líneas cambiadas. Por ritmo o voz no se
reabre la investigación; solo un error material respaldado la reabre.

## 6. Revisión: ya no es un paso suelto

En la tercera ronda todas las revisiones sacaron 3. La que eligió fue la única que **auditaba la evidencia** (qué
afirmación no pudo comprobar y contra qué fuente revisarla) y daba un diagnóstico accionable. Y dejó una duda que
sigue abierta: en un guion espera chisme, drama, altos y bajos; en un ensayo no, así que una revisión de ensayo no le
dice si el guion engancha.

En la ronda a ciegas la revisión que mejor le pareció fue la más ordenada, y la peor fue una lista de arreglos sin
contexto («siete preguntas antes de la final») desconectada de lo que el episodio ya tiene planeado. Entrega así:

1. **Contexto** en un párrafo: de qué trata el guion, su **pregunta central**, su idea central y si el guion la
   contesta.
   En AI-News-Daily salen de `episode_plan.json` (`central_question`, `thesis`, `narrative_arc`,
   `closing_question`); `guion.py importar` las pone en el encabezado y `revisar` las imprime arriba.
2. **El arco contra lo planeado**: dónde se abre la historia, dónde cambia la lectura (revelación, giro), si la
   pregunta final llega ganada y si el cierre resuelve lo que abrió la apertura.
3. **3 a 5 cambios** con subtítulo corto, la línea exacta, qué se siente al oírlo y el arreglo. Sin conteos sueltos.
4. **Lo que se conserva tal cual** y el **veredicto** GO o REVISAR.

Con números (duración, segundos por escena) usa la tabla de `guion.py revisar`; la prosa va alrededor.

**Decisión del 23 dic 2026:** él eligió partir la revisión en dos. La parte de evidencia va **antes de escribir**,
al responder cada pregunta (`references/auditoria.md`, `guion.py auditar`). La parte del guion es la **curva
dramática** (§7). El formato de arriba sigue sirviendo si él pide una revisión completa.

## 7. Curva dramática

Un guion tiene altos y bajos; un ensayo puede darse el lujo de no tenerlos. Para cada escena pregunta:

- **¿Qué la sube?** Alguien con nombre que tiene que decidir, chisme (quién hizo qué, quién se equivocó, quién lo
  supo y no dijo), un conflicto, una revelación que cambia lo que creíamos, una cifra que sorprende.
- **¿Qué la aplana?** Varias ideas abstractas seguidas, sin nadie ni nada en juego; una explicación que solo prepara
  la siguiente; repetir la tesis con otras palabras.
- **¿Dónde está el pico?** Debe haber al menos uno fuerte antes de la mitad y otro cerca del final. Más de 4 minutos
  sin un momento alto se sienten largos.

`guion.py curva` lo aproxima con reglas fijas: parte de la intención de la escena (una revelación pesa más que una
explicación), sube si hay nombres propios o palabras de conflicto (pero, error, nadie, se desplomó…) y baja si hay
muchas palabras abstractas (-ción, -dad, -ismo) sin nadie en escena. Cuenta instituciones como nombres. Es un mapa
para saber dónde mirar; no mide si engancha. Para mejorar un tramo plano: mete a una persona que decide, adelanta
la consecuencia, convierte la explicación en la pregunta que alguien se hizo en ese momento, o corta.
