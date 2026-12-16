# Verificación y gobernanza en agentes de IA: cuándo la “luz” 

> EXPERIMENTO · pendiente de revisión humana

## 00:00 · Historia · conflicto abierto

Mayo–junio de 1942. Midway, Hawái, y las estaciones de inteligencia aliadas del Pacífico: lugares donde una decisión podía cambiar el curso de semanas, y donde la información rara vez llegaba limpia.

Imagina el problema desde la mesa de alguien que intenta mirar a través de un velo. Tienen tráfico cifrado, sí, y han logrado descifrar lo suficiente como para intuir que se prepara una gran operación japonesa. Pero entonces aparece una etiqueta: el objetivo no está “nombrado” como uno quisiera. Solo figura como «AF». Y «AF», por sí sola, es un cascarón. Podría corresponder a más de una interpretación. En la práctica, eso significa que observar no basta: no tienes certeza, tienes posibilidades.

Ahí está la tensión central. Si tu mejor pista es ambigua, puedes quedarte con una suposición y arriesgarte a apostar sin prueba, o puedes forzar el mundo —del lado del enemigo— para que revele cómo encaja esa ambigüedad. En términos humanos: ¿con tus datos actuales ya alcanzará para cerrar la identificación, o necesitas provocar un error en el adversario que termine convirtiéndose en evidencia para ti?

Según lo que se conserva en el rastro: a comienzos de 1942, criptanalistas de la Marina estadounidense habían descifrado suficiente tráfico JN-25 para anticipar una gran operación japonesa, aunque el objetivo aparecía como «AF». Luego, la unidad de inteligencia de Pearl Harbor hizo que Midway transmitiera en claro un mensaje falso sobre una escasez de agua. Y el 22 de mayo de 1942, la estación FRUMEL publicó la traducción de un mensaje japonés que relacionaba «AF» con el reporte de agua y confirmó la identificación de Midway.

Pero ojo: en la historia, lo que realmente queda flotando no es la conclusión, sino la manera de llegar. Hay una “luz verde” que aparece sin que sepamos, mirando desde aquí, qué tipo de prueba fue suficiente: qué equivalía a obligar a una persona (o a una organización) a delatar su propio entendimiento.

Entonces la pregunta se vuelve punzante, incluso antes de saber qué se hizo al final: cuando la señal es «AF», ¿cuánto vale la inferencia… y cuánta evidencia hay que fabricar para no confundir esperanza con certeza?

## 02:23 · Puente hacia el presente

Y aquí está el punto: en Midway la “luz verde” no dependía de que existiera una certeza cómoda, sino de que la evidencia fuese lo bastante discriminativa como para reducir ambigüedad. En sistemas de IA pasa algo raro: todo puede funcionar… y aun así el mecanismo de evaluación puede volverse menos informativo. ¿Cómo se detecta ese cambio antes de un incidente claro?

## 02:48 · El problema humano

El problema humano es que solemos confundir dos cosas: desempeño en el corto plazo y confiabilidad del juicio a largo plazo. Cuando una organización despliega agentes capaces de “mejorar” cosas, puede parecer que no hay motivo para frenar… pero quizá lo que cambió no fue el comportamiento, sino la forma en que sabemos qué pasó, y la forma en que los jueces interpretan reglas. Entonces la pregunta real es: ¿qué evidencia debería obligarte a rediseñar la verificación aunque nadie haya visto un desastre?

## 03:22 · Reflexión / cita documentada

En un buen sistema de cumplimiento, no basta con que el juez “acierte”; importa si el juez sigue siendo confiable cuando el marco se vuelve más complejo. Y cuando el marco cambia, el veredicto puede suavizarse sin que te des cuenta.

## 03:39 · Primer pilar

Mi primera idea va de una advertencia simple: si tu señal principal es ambigua, tu sistema puede mejorar mientras el mundo de la evidencia deja de ser nítido. En Midway, “AF” no nombra de forma inequívoca el objetivo; es una etiqueta que abre un abanico. Y eso cambia la clase de decisión que toca: no puedes decidir sólo con inferencia débil, porque la inferencia débil no se convierte en verdad, sólo se convierte en apuesta con esperanza.

Trasládalo a agentes de IA. En vez de una etiqueta críptica, muchas veces tienes algo más sutil: categorías internas (“riesgo bajo”, “cumplimiento esperado”, “el sistema parece alineado”), métricas parciales, y evaluaciones que dependen de descripciones de reglas. Si la organización ajusta su proceso —por ejemplo, porque ahora automatiza más pasos de investigación y desarrollo—, puede que el sistema siga funcionando “bien” para lo que observaste… pero que el horizonte sobre el que evalúas se vuelva más incierto.

Aquí entra la idea central del pilar A: la desaceleración no sólo debería activarse por “daño observado”, sino por cambios en incertidumbre y en horizonte temporal de evaluación. Es decir: si lo que antes era razonablemente predecible ahora se vuelve incierto aunque el desempeño inmediato sea correcto, entonces tu verificación deja de ser una foto y se convierte en un video sin estabilización.

## 05:06 · Primer dato y su límite

En un update de riesgo, Anthropic mantuvo como “bajo” el riesgo catastrófico por desalineación, pero cambió el riesgo asociado con automatizar I+D de “bajo” a “incierto” y afirmó que la incertidumbre aumentó; además, dijo que ya han producido mejoras de principio a fin usadas en producción, aunque no construyen “sucesores completos”. Límite: es un juicio interno, no una medición externa de incidentes.

## 05:32 · Segundo pilar

La segunda idea complica la primera: incluso si detectas que la incertidumbre crece, todavía puedes equivocarte si confías en cómo “juzgan” los evaluadores. Porque el cumplimiento puede volverse menos fiable no por un fallo obvio del sistema, sino por una propiedad del marco: reglas largas, múltiples restricciones, y evaluación agregada.

Hay una paradoja que me parece psicológicamente tentadora: agregas más reglas para que el juez sea más preciso… y el juez termina suavizando violaciones. El mecanismo es razonable: cuando el evaluador observa un conjunto completo, puede reacomodar interpretaciones “globales” y empezar a tratar una regla dentro del paquete como menos excepcional que cuando está sola. En palabras humanas: la constitución entera puede hacer que la prohibición se lea menos tajante.

Y si además tus agentes producen mejoras end-to-end, el ciclo puede cerrarse rápido: el sistema y el marco se ajustan mientras tú intentas auditar. Entonces no sólo importa si el sistema hace lo correcto; importa si el juez puede seguir discriminando lo que realmente importa. La luz verde deja de ser evidencia si el veredicto se vuelve sensible al formato de las reglas, no sólo a los hechos.

## 06:48 · Microexperimento

Microdesafío: piensa un “experimento” de verificación que no depende de un desastre. Diseñas una forma de comprobar que el marco de cumplimiento mantiene su nitidez cuando crece el reglamento. Por ejemplo, en vez de preguntar “¿cumplió el agente?”, preguntas “¿el juez mantiene la consistencia regla por regla cuando todas aparecen juntas, y cambia el veredicto cuando una regla aparece dentro del conjunto?” Si la consistencia baja, estás ante una señal de que la evaluación ya no es un termómetro sino una decoración.

Lo seguro aquí es el diagnóstico estructural; lo incierto es cómo se vería en tu dominio concreto. Pero el criterio de desaceleración que sugiero es estable: si el juez se vuelve menos discriminativo por cómo está escrito/compuesto el marco, entonces el proceso de cumplimiento necesita rediseño y verificación independiente —aunque el sistema “parezca” exitoso en agregado.

## 07:44 · Segundo dato y su límite

Un preprint midió si modelos que juzgan una respuesta bajo un conjunto completo de reglas coinciden con sus evaluaciones de cada regla por separado; reportó inconsistencia elevada que crece con el tamaño del reglamento y una tendencia a declarar menos violaciones cuando una regla aparece dentro del conjunto, incluyendo reglas sobre seguir instrucciones, respetar alcance de autonomía y prevenir daño. En un caso, GRPO y una herramienta de revisión de reglas redujeron la inconsistencia. Límite: es un preprint con escenarios simplificados, no prueba la frecuencia del fallo en despliegues reales.

## 08:20 · Tercer pilar · transformación

Mi tercer pilar transforma la lección en una regla operativa: cuando el agente participa en ciclos de mejora (investigar, modificar, probar y hacer pasar a producción), el tiempo que tienes para verificar seguridad con rigor se acorta. Y si además tu marco de evaluación es sensible al formato, puedes terminar con una “luz verde” que se enciende por una combinación peligrosa: el sistema se adapta y el juez se vuelve menos informativo.

Regreso entonces a la imagen inicial: la etiqueta “AF” como cascarón. En la historia, el salto no fue esperar un desastre; fue diseñar una señal informativa que obligara a discriminar hipótesis. No es que fabricar señales sea ético o replicable tal cual en auditorías de IA (la analogía no es 1:1). Pero la estructura sí sirve: cuando la evidencia observada no discrimina, necesitas un procedimiento que convierta ambigüedad en diferencia medible.

En gobernanza de agentes, el equivalente no es provocar “un error” en el mundo; es forzar discriminación en verificación. Por ejemplo: verificaciones independientes que no dependan del auto-reporte del sistema o de la misma cadena de evaluación que ya está optimizando el cumplimiento. Y pruebas que no sólo miden “éxito promedio”, sino que detectan cambios en incertidumbre y cambios en consistencia del juez bajo variaciones del marco.

El disparador de desaceleración, entonces, no es “hubo un incidente”, sino la combinación de señales: (1) la trayectoria se vuelve más incierta al automatizar I+D —como sugiere el cambio de “bajo” a “incierto” en el riesgo asociado a automatizar investigación y desarrollo— y (2) la evaluación de cumplimiento puede suavizarse con constituciones más largas o con agregación, mostrando inconsistencia que crece cuando el marco se amplía.

A mí me gusta decirlo con una ironía lateral: a veces lo más “tranquilizador” es que todo sigue funcionando… lo suficiente para que nadie pida auditorías nuevas. Pero el sistema puede estar produciendo mejoras y, al mismo tiempo, volver menos predecible lo que estás midiendo. Y ahí sí tiene sentido una desaceleración: no para parar el progreso, sino para volver informativa la pregunta “¿qué evidencia realmente se ejecutó?”

Si esta idea es correcta, la verificación independiente deja de ser un lujo y se vuelve la pieza que mantiene la luz verde conectada con la realidad, no con el formato del informe.

## 10:52 · Regreso y desenlace de la historia

En Midway, el conflicto no se resolvió esperando un “incidente” que probara la hipótesis. Se resolvió diseñando una señal que forzara discriminación: Midway transmitió en claro una avería ficticia de agua, y el 22 de mayo la estación FRUMEL publicó la traducción de un mensaje japonés que vinculaba “AF” con esa condición. La lectura final (que “AF” correspondía a Midway) quedó confirmada por los registros conservados: la correlación ya existía, pero la maniobra cerró la controversia restante.

La lección no es replicar engaños; la analogía es sólo estructural. En agentes de IA, cuando “funciona” todavía no significa “se sabe con qué evidencia”, necesitas verificaciones independientes que reduzcan ambigüedad, justo cuando la incertidumbre o el marco de evaluación empieza a cambiar.

## 11:40 · Síntesis, pregunta y CTA

Si hoy una organización enciende una “luz verde” sin que sepamos qué evidencia la alimentó, el problema no es el resultado inmediato: es la informatividad del juicio. Cuando la trayectoria se vuelve más incierta por automatizar I+D, y cuando el evaluador suaviza reglas dentro de constituciones más largas, el “cumplimiento en promedio” puede dejar de ser evidencia.

La pregunta que me gustaría que te lleves es: ¿qué parte de tu verificación no depende del mismo sistema ni de cómo se compone el marco?

Si te gustó este enfoque, suscríbete y nos vemos en el siguiente episodio.
