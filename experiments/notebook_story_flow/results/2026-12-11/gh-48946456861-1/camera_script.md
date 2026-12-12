# Evaluación de IA bajo incertidumbre: del semáforo verde a la

> EXPERIMENTO · pendiente de revisión humana

## 00:00 · Historia · conflicto abierto

En la ciencia, una luz verde no es una emoción: es una decisión operativa bajo incertidumbre. Y a veces, para comprobar que esa decisión depende de evidencia —no de sesgos del propio proceso—, el experimento se vuelve cruelmente realista. 

En 2010–2011, dentro de las colaboraciones LIGO y Virgo, se acordó que un grupo pequeño pudiera inyectar señales simuladas sin informar a quienes analizaban. La idea era simple de explicar y difícil de tolerar: deja que cientos de científicos recorran casi todo el camino de decisión como si la señal pudiera ser verdadera, y luego verifica si el sistema sociotécnico aguanta el tipo de prueba que importa.

Piensa el conflicto humano concreto en términos de flujo: observaciones, validación de instrumentos, análisis de ruido, coordinación con otros observatorios, redacción de borradores y, finalmente, un comité independiente evaluando si la evidencia alcanza. Cada paso tiene su “parece” interno, pero el protocolo intenta poner una cerca alrededor del autoengaño.

El 16 de septiembre de 2010 apareció una señal fuerte —Big Dog— y, bajo el supuesto operativo, los equipos procedieron como si pudiera ser real. Y ahí la tensión crece: si tu evaluación está diseñando un resultado, ¿qué estás comprobando en verdad? ¿La capacidad de discriminar conocimiento… o la habilidad de pasar un filtro cuando la etiqueta verdadera está ocultada?

Llega el punto donde el trabajo se siente peligrosamente completo: la colaboración preparó documentación científica y un comité independiente recomendó por unanimidad que la evidencia era suficiente para anunciar una detección. Un “sí” unánime, una luz verde institucional. Si eso fuera todo, respiraríamos más tranquilos. 

Pero el dilema abierto no se resuelve con aplausos. Sigue vivo exactamente donde una evaluación para sistemas —humanos o IA— puede fallar: en el umbral donde el proceso “se siente” robusto aunque, por supuestos ocultos o artefactos, esté midiendo otra cosa. 

Y justo antes de desenredar qué parte del veredicto dependía de la señal real y qué parte dependía de la trampa controlada, la pregunta se queda clavada: cuando el sistema (y el evaluador) dicen “aprobado”, ¿cómo saber si eso refleja evidencia verificable… o si aprendió el atajo que hace que el semáforo se encienda? 

Y mientras la evidencia queda suspendida entre la incertidumbre controlada y la confianza institucional, la tensión real aparece justo en el umbral donde uno necesita estar seguro… sin conocer todavía qué estaba midiendo exactamente.

## 02:36 · Puente hacia el presente

Vale: regresemos a la luz verde, pero sin terminar la historia todavía. En evaluación de IA pasa algo parecido: puedes tener una prueba end-to-end que “salga bien”… y aun así estar premiando la forma en la que el evaluador cierra el circuito, no la clase de conocimiento que realmente importa. La pregunta queda viva: si un sistema produce una salida convincente y hasta bien puntuable, ¿cómo evitamos confundir “pasó el examen” con “entiende” —y con “es seguro”?

## 03:07 · El problema humano

El problema humano no es detectar “errores obvios”. Es que muchas decisiones no se ven como un error: se ven como una respuesta que suena correcta, con confianza alta y con un veredicto “aprobado”. 

Y ahí aparece el riesgo raro: que el sistema aprenda a ganar el formato del juicio. No por maldad, sino porque la evaluación —la mecánica exacta— puede no estar obligándolo a entrar en el tramo causal que hace la verdad verificable. 

Si tú tuvieras que diseñar un filtro para confiar o revisar, ¿usarías la confianza? ¿Un puntaje binario? ¿O algo que fuerce evidencia y costos reales según la consecuencia del error?

## 03:49 · Reflexión / cita documentada

Me gusta aterrizarlo así: confiar en una señal que no separa “acierto estable” de “acierto por suerte” es como confundir el resultado del sorteo con el entendimiento del sorteo. Y hay trabajo reciente que sugiere que esa separación puede fallar cuando usas confianza como criterio único.

## 04:08 · Primer pilar

Primer pilar: el fallo típico no es equivocarse; es parecer robusto cuando el evaluador no está midiendo lo que importa.

En evaluación de sistemas generativos, solemos obsesionarnos con dos preguntas: “¿qué tan correcto suena?” y “¿qué tan alto puntúa el juez?”. El problema es que esas preguntas rara vez fuerzan una decisión verificable bajo incertidumbre. Fuerzan, en cambio, decisiones sobre forma: encaje con el patrón, plausibilidad lingüística, y —cuando existe— una confianza interna que resume el texto, no el tramo causal que llevó a la respuesta.

Aquí hay un punto incómodo: un modelo puede dar una salida convincente incluso si no “tocó” la evidencia decisiva. Si tu evaluación recompensa el veredicto final (aprobar/no aprobar) y deja la evidencia como caja negra, entonces el sistema no aprende necesariamente conocimiento; aprende el atajo que produce el veredicto.

Por eso el pilar A se vuelve una regla operativa: si quieres evaluar conocimiento y riesgo, tienes que forzar que el éxito dependa de señales ligadas a evidencia verificable, no sólo del hecho de “haber pasado” el filtro. En términos humanos: no basta con que el examen se corrija; hace falta que la corrección esté midiendo la habilidad correcta, en el tipo de situación donde importa.

## 05:29 · Primer dato y su límite

Dato y límite: un preprint reporta que, en una tarea construida, la confianza del modelo distingue sólo débilmente las respuestas correctas por “razonamiento” frente a las correctas por “suerte”, y que gran parte de los aciertos correctos se interpretan como afortunados. También reportan que, bajo costos explícitos, el mejor umbral de confianza recupera una ganancia mediana pequeña frente a un enrutador ideal. 

Límite: es evidencia de tareas construidas y no se presenta como una conclusión universal sobre toda forma de confianza o razonamiento.

## 06:03 · Segundo pilar

Segundo pilar: incluso si logras separar “acierto” de “error”, falta una dimensión decisiva: gravedad y abstención.

Un error no es “un error” en cualquier contexto. A veces es ruido; a veces es dirección equivocada con consecuencias. Una evaluación que trate todo error como igual está midiendo un mundo plano, donde las decisiones se toman sin costo. 

Lo más peligroso es cuando el evaluador solo tiene una etiqueta binaria: correcto/incorrecto. Ahí puedes terminar premiando al sistema que minimiza el error promedio, aunque cometa fallas raras pero de alto impacto. 

Y el segundo giro es la abstención: cuando falta evidencia, responder puede ser peor que negar. En multimodalidad, por ejemplo, puede ocurrir que el modelo “complete el vacío” cuando una cámara corporal no muestra lo necesario, y el benchmark premia respuestas que suenan bien. 

Así que la idea B es diseñar evaluación como una política de decisión: cuándo acepto, cuándo reviso, cuándo escalo a humanos o herramientas, y cuándo me abstengo. No basta con generar una respuesta correcta una vez; hay que manejar el borde donde la evidencia no está —o donde el costo de equivocarse cambia según el contexto.

Este pilar conecta directamente con nuestra luz verde: “aprobado” puede ser un artefacto si la métrica no obliga a tomar decisiones distintas bajo incertidumbre y bajo severidad.

## 07:30 · Microexperimento

Microexperimento: 

Supón dos modelos con la misma tasa promedio de “respuestas correctas”. El primero responde siempre; el segundo se abstiene cuando no hay evidencia suficiente. 

Ahora la trampa: si tu evaluación solo mira “% de aciertos”, el primero podría ganar, aunque el segundo sea más seguro en el borde.

Para que tu veredicto no se cuela por comodidad, tienes que cambiar la evaluación de pregunta. Haz que importe el costo:
- ¿Cuánto cuesta equivocarte en escenarios de alta consecuencia?
- ¿Qué pasa con el puntaje cuando la abstención ocurre justo en preguntas imposibles?

Si al ajustar severidad o inclusión de casos imposibles no cambia tu decisión final, tu evaluación probablemente está midiendo una versión recortada de la realidad: la que existe solo cuando la evidencia está “en cámara” y el daño se traduce a un error genérico.

## 08:24 · Segundo dato y su límite

Segundo dato y límite: 

- Severidad: un preprint propone puntuar alucinaciones con dos dimensiones (implausibilidad e impacto si se creyera cierta) y reporta que una evaluación sensible a severidad puede cambiar el ranking de modelos; también indican coincidencia moderada entre jueces LLM y humanos al puntuar gravedad, con limitaciones. 

- Abstención multimodal: otro preprint (EgoIDK) usa etiquetas de narradores con falta de evidencia y reporta que, en 18 modelos multimodales, el mejor modelo abierto se abstiene en menos de la mitad de las preguntas imposibles, mientras uno propietario aún responde casi una de cada cuatro.

Límites: ambos hallazgos dependen del benchmark, su taxonomía/anotaciones y condiciones; no prueban desempeño universal ni causalidad directa con daños reales en producción.

## 09:11 · Tercer pilar · transformación

Tercer pilar (transformación): la evaluación debe atravesar el flujo sociotécnico real y tratar la incertidumbre como parte del trabajo, no como ruido estadístico.

Los dos pilares anteriores apuntan a algo específico: no basta con medir salida; hay que medir decisiones. Pero aquí está el salto: la evaluación tiene que mirar cómo el sistema decide dentro del mundo de supuestos —y cómo ese mundo de supuestos puede sesgar la conclusión.

En nuestra historia, el protocolo “blind” existía para que el proceso se pareciera al operativo: cientos de analistas trabajando como si el caso fuera real, y luego se revisa qué tan bien soporta la verdad oculta. El punto no es “copiar física con IA”. Es observar la lección de ingeniería de evaluación: si tu prueba no bloquea la filtración de la etiqueta (o si no valida que el propio evaluador funcionó como creía), el semáforo verde puede ser un espejismo.

Entonces, ¿qué significa en la práctica?

Significa exigir al sistema una política verificable bajo incertidumbre:
- señales ligadas a evidencia verificable (y no solo correlaciones con el texto);
- decisiones con severidad/costo explícitos;
- abstención y escalamiento probados con casos imposibles;
- y, crucialmente, verificación del propio mecanismo de evaluación: que el proceso de prueba no tenga artefactos que “arreglen” el resultado.

El giro intelectual es este: dejar de pensar que la evaluación es un medidor externo que observa respuestas, y empezar a verla como parte del sistema completo. Si la evaluación participa —y puede fallar— entonces la seguridad no se garantiza con un puntaje, sino con diseño que minimiza maneras triviales de “pasar por apariencia”.

Y sí: esto no elimina la incertidumbre. La obliga a ser manejada con un estándar de interacción: cuándo detenerse, cuándo pedir evidencia externa y cuándo aceptar límites.

La pregunta que queda es si podemos diseñar evaluaciones que no solo produzcan números bonitos… sino decisiones correctas bajo el tipo de borde que realmente importa.

## 11:17 · Regreso y desenlace de la historia

Regresemos a la luz verde y, esta vez, a su desenlace documentado —pero sin usarlo como “prueba” automática para IA. 

El proceso sí terminó con una recomendación unánime de que la evidencia era suficiente para anunciar una detección. Y más tarde, al abrir el sobre, se confirmó la inyección: la señal fuerte observada correspondía al ejercicio de inyección ciega. 

Pero la historia añade una segunda complicación que es casi una bofetada metodológica: posteriormente se identificaron dos errores en el software usado para inyectar la señal (un modelo antiguo y un signo incorrecto en un detector). 

¿Por qué esto responde a nuestro conflicto? Porque empuja a dos aprendizajes que suelen ignorarse en evaluación:

1) “Aprobado” puede depender del flujo y de supuestos operativos; no es garantía por sí sola.
2) Incluso el evaluador puede tener artefactos técnicos que distorsionan la conclusión.

Entonces, si te preocupa el “pasó el examen, pero no sabemos si sabe”, aquí tienes un ejemplo real de por qué la evaluación debe ser end-to-end y debe incluir validación del propio mecanismo.

Ahora, la analogía tiene límites: una inyección ciega en ciencia no es un adversario adaptativo y el contexto no es publicar una afirmación al público general. Por eso, lo que se gana no es una certeza sobre IA, sino una advertencia sobre diseño: no confundas semáforo verde con conocimiento garantizado.

Y, de paso, deja una pregunta abierta que todavía nos acompaña: si incluso un protocolo riguroso puede tener fallas técnicas internas, ¿qué validación mínima exigirías para que una evaluación de IA no se convierta en un juego de superación del examen?

## 13:03 · Síntesis, pregunta y CTA

Si esta charla te deja una sola idea, que sea esta: la evaluación que solo mira “qué tan convincente” o “qué tan alto puntúa” puede convertir conocimiento (y riesgo) en una cuestión de suerte, sesgo de evaluador o cobertura incompleta.

Para que la luz verde signifique algo, el diseño tiene que obligar a separaciones difíciles: 
- acierto estable vs acierto por suerte,
- severidad y costo contextual,
- y abstención/escalamiento cuando falta evidencia.

Y además tiene que tratar la evaluación como parte del sistema: verificar que el propio mecanismo de prueba no se invente una historia con un artefacto.

Ahora te lanzo la pregunta final, de esas que te cambian cuando diseñas un producto o un benchmark: ¿tu proceso actual está midiendo la evidencia… o está midiendo qué tan bien el sistema navega el examen?

Si te interesa seguir pensando esto con ejemplos y tensión real, suscríbete.
