# Desenlace: la luz verde no garantiza la intención correcta

> EXPERIMENTO · pendiente de revisión humana

## 00:00 · Historia · conflicto abierto

Sur de Londres, Reino Unido. Entre 1849 y 1856, en esas calles donde la gente vive una puerta al lado de la otra, el “agua” no es una sola: cambia según la compañía que la capta, la conduce y la entrega.

A nosotros nos suena obvio que el vecindario comparte el mismo líquido, pero aquí la intuición falla. Dos compañías abastecían domicilios intercalados en varias calles del sur de Londres. El resultado social parecía mezclado, como si el barrio fuera una sola cosa. El problema llega cuando tratamos esa apariencia como si fuera evidencia causal.

Entre 1849 y 1854, la Lambeth Water Company trasladó su toma a Thames Ditton, aguas arriba, fuera del foco de mareas y aguas residuales de Londres. Mientras tanto, Southwark and Vauxhall continuó obteniendo agua del Támesis en una zona contaminada por descargas urbanas. Y ese contraste, junto con la intercalación de viviendas, crea la clase de comparación que luego se describe como un “experimento natural”: no porque todo sea perfecto, sino porque una fuente externa modificó la captación mientras el “entorno de vecindario” permanecía mezclado.

Entonces, la pregunta humana concreta se vuelve quirúrgica: si las muertes por cólera se “ven” en el vecindario, ¿cómo separas lo que la gente realmente tomó —la condición relevante— de todo lo demás que también se comparte por vivir cerca? John Snow investiga casa por casa qué compañía suministraba agua a los domicilios donde se habían producido muertes por cólera. No puede asignar exposición al azar; trabaja con mezcla social y con una separación externa en la captación.

Y aquí es donde yo quiero detenerme. La máxima tensión no es la cifra final como si cerrara el debate, sino la tentación de confundir “la historia que encaja” con “la condición que define el objetivo”. En el caso descrito, además, hay incertidumbres: la asignación por compañía no fue aleatoria formalmente y los registros del siglo XIX pueden tener errores de medición. Aun así, el hallazgo se suele considerar muy fuerte para apoyar la transmisión hídrica.

En agentes que producen análisis o código, esa misma tentación adopta otra forma: que una luz verde de “aprobado” parezca un cierre, cuando quizá solo cerró la forma del producto. El punto no es que el caso de Snow pruebe que cualquier sistema se equivoca siempre, sino que nos obliga a exigir una comparación que conserve la condición relevante cuando el resto se ve mezclado o convincente.

## 02:41 · Puente hacia el presente

Volvamos a tu pregunta central sin contar el desenlace: cuando un agente científico o clínico decide por nosotros, ¿qué evidencia conserva (o pierde) sobre intención, reglas y condiciones relevantes, y cómo evitamos que lo aprobable por fuera sea otra cosa por dentro?

## 02:58 · El problema humano

El problema humano es que la salida “bien hecha” puede ser la peor noticia para la intención. Cuando una automatización ejecuta pasos completos —y devuelve algo presentable— nos cuesta notar que quizá cambió la pregunta relevante. Lo inquietante no es solo que falle; es que falle como éxito.

## 03:18 · Reflexión / cita documentada

En un benchmark biomédico, cuando reglas consecuentes quedaron abiertas, la fidelidad del conjunto de candidatos cayó en dos tareas, y los fallos cambiaron hacia análisis ejecutables que podían modificar el objetivo o calcular mal.

## 03:32 · Primer pilar

Mi primera hipótesis es incómoda: la confiabilidad no se rompe principalmente por falta de capacidad, sino por falta de memoria verificable sobre intención y restricciones. En términos simples: no basta con que el sistema entregue un resultado que “encaja” en el formato. Necesitamos recordar —y poder verificar— cuáles eran las condiciones relevantes en ese momento.

En el caso de Snow, esa necesidad aparece porque la exposición no puede asignarse al azar de forma moderna; la evidencia depende de comparar domicilios intercalados bajo condiciones distintas de captación de agua. No es narrar mejor, sino conservar la condición relevante cuando el vecindario mezcla contextos.

Ahora piensa en agentes que hacen ciencia o análisis clínico. Si aprenden a ejecutar un procedimiento y luego guardan esa experiencia como una habilidad reutilizable, el sistema ya no empieza desde cero: arranca con una memoria de cómo se resolvió antes. Eso puede ahorrar tiempo, sí, pero también puede arrastrar supuestos sobre qué decisiones estaban dadas por hecho, y qué parte del objetivo era realmente fija.

Por eso el primer pilar de esta tesis es acotado: en tareas donde la intención depende de reglas o condiciones, la automatización no solo debería completar tareas; también debería transportar, de manera legible y verificable, qué condiciones definen el objetivo. De lo contrario, la verificación tardía se vuelve frágil: es posible que el proceso ya “cerrara” una forma convincente mientras la intención quedaba implícitamente reescrita.

Y en el espíritu de Snow, esto no se resuelve solo mirando el “mapa” completo del barrio: se resuelve exigiendo una comparación que conserve la condición relevante, y reconociendo que la evidencia observacional tiene límites (por ejemplo, falta de aleatorización formal y posibles errores de medición).

## 05:24 · Primer dato y su límite

En un flujo de proteómica retiniana, los autores reportan que, cuando reglas consecuentes quedaron abiertas, la fidelidad del conjunto de candidatos cayó en dos tareas (se reportan caídas de 0.415 y 0.417). Además, los fallos cambiaron: pasaron de no completar a producir análisis ejecutables que podían modificar el objetivo o calcular mal.

## 05:46 · Segundo pilar

Segundo pilar: reutilizar habilidades “exitosas” puede transferir supuestos y dependencias como si fueran conocimiento operativo. Ojo: no es una acusación contra la reutilización en sí; es una hipótesis conceptual sobre el riesgo cuando esa experiencia se reutiliza sin transportar explícitamente las restricciones bajo las cuales se validó.

Mira CASCADE como ejemplo de lo que la industria llama “habilidad transferible”. En el artículo reportado, CASCADE convierte procedimientos exitosos en habilidades ejecutables y reutiliza esa memoria en tareas posteriores. También se reporta desempeño contextualizado en SciSkillBench: se presentan resultados para comparaciones con y sin memoria, y se describe un salto para un modelo cuando la memoria se construye por GPT-5.

El punto aquí no es concluir que ese incremento garantice preservación de intención en cualquier contexto. Lo que sí podemos decir, como hipótesis: si una habilidad encapsula no solo el “cómo”, sino también el “bajo qué condiciones funcionó”, el sistema puede empezar a operar con una versión implícita del objetivo. En un escenario así, una salida “completa” puede volverse difícil de contrastar, y entonces la verificación tardía corre el riesgo de no detectar que la pregunta real cambió.

Esto conecta con el motivo recurrente que queremos vigilar: la luz verde de “aprobado” no es, por sí misma, evidencia de fidelidad del objetivo. En el benchmark biomédico se observa que abrir reglas consecuentes puede alterar la fidelidad; y en términos de diseño de agentes, la traslación de memoria puede crear condiciones donde el usuario solo ve el resultado ejecutable.

Así, el segundo pilar queda formulado como requisito de auditoría (no como hecho): la trazabilidad del objetivo debería viajar con lo que se ejecuta, no solo con el reporte final. Si lo que viaja es una habilidad sin manifiesto verificable de restricciones, la verificación puede volverse demasiado tardía o demasiado global.

## 07:45 · Microexperimento

Microdesafío para aterrizarlo: en pruebas, obliga al pipeline a producir explícitamente un “resumen verificable” de reglas/condiciones que definían el objetivo antes de ejecutar. Luego, comprueba que ese resumen coincide con el contexto actual. Si no aparece o no coincide, no hay aprobación: no basta con que corra el código; se audita si el contrato viajó.

## 08:08 · Segundo dato y su límite

En CASCADE, según se reporta, se convierte la experiencia de procedimientos exitosos en habilidades ejecutables y transferibles, y se reutiliza esa memoria en tareas posteriores. En SciSkillBench (116 tareas de ciencia de materiales y química), se reporta 94.5% de éxito con GPT-5 “sin memoria” y se describen comparaciones con otros sistemas; además, con memoria construida por GPT-5, se reporta un salto en una evaluación descrita con GPT-4.1-mini (de 72.8% a 96.6%). Los autores describen estos resultados dentro de un benchmark creado para el estudio y demostraciones seleccionadas; no se reporta evidencia de autonomía científica general ni de descubrimientos reproducibles sin supervisión.

## 08:50 · Tercer pilar · transformación

Tercer pilar: auditar sin caer en auditorías tardías. Si la luz verde funciona como motivo recurrente, el giro real no es “probar que la máquina falla”, sino cambiar qué significa aprobar.

La transformación que propongo es exigir contratos legibles —estados y restricciones— que viajen con cada relevo del sistema. En el sentido práctico: cada vez que una habilidad reutilizada se invoca, cada vez que se ejecuta un análisis, o cada vez que se toma una decisión potencialmente abierta, el sistema debería presentar qué parte del objetivo estaba cerrada y cuáles estaban explícitamente abiertas.

Imagina el dilema de Snow, pero dentro de un sistema que produce código. En Snow, la comparación se apoya en una diferencia externa en captación y en la intercalación de domicilios; aun así, se reconoce que no fue aleatorización formal y hay incertidumbres de medición. Lo que el caso enseña, entonces, es estructura de auditoría causal: unir el resultado a la condición relevante, no solo al “relato” del vecindario.

En tareas biomédicas (como el benchmark descrito), también se ve que cuando reglas consecuentes quedan abiertas, la fidelidad puede caer y los errores pueden pasar de “no completar” a “terminar otra cosa” con apariencia de ejecución correcta. Entonces, medir solo completitud y ejecutabilidad no garantiza fidelidad del objetivo.

Aplicación concreta: define un artefacto de intención (un “contrato” o “manifiesto verificable”) que incluya qué decisiones estaban cerradas, qué parte estaba explícitamente abierta, qué criterio define el objetivo y qué versión de herramientas/pipeline afecta la ejecución. Ese manifiesto debería verificarse localmente en el punto de relevo, no al final. Y si hay memoria de habilidades, el contrato debería ligar cada habilidad con las restricciones bajo las que fue validada, para evitar que el sistema herede supuestos sin que el usuario los vea.

Con esto, la respuesta a tu pregunta vuelve a ser verificabilidad: cuando un agente científico o clínico toma decisiones por nosotros, la evidencia que más importa no es solo la que aparece en el resultado, sino la que viaja como contrato legible con estados y restricciones. La forma de reducir el riesgo de que el error sea “demasiado convincente” es exigir que la intención sea verificable antes y durante la ejecución, no solo después del reporte.

(Como límite explícito: esto es un diseño/hipótesis de auditoría. Los benchmarks citados no demuestran que el mecanismo ocurra igual en todos los dominios ni que cualquier despliegue escalonado sea equivalente.)

## 11:30 · Regreso y desenlace de la historia

Al final, lo valioso —y no solo convincente— del caso de Snow es el mismo “criterio de amarre” que buscamos cuando un agente produce análisis completos: unir el resultado con la condición real, no con la apariencia de vecindario que suena coherente.

En el sur de Londres, el cambio clave fue externo: Lambeth trasladó su toma a Thames Ditton, aguas arriba; Southwark and Vauxhall siguió tomando del Támesis en una zona contaminada por descargas urbanas. Como las viviendas de ambas compañías estaban intercaladas, Snow pudo vincular las muertes por cólera con el proveedor real en cada domicilio.

En el análisis por vivienda de 1854, según se reporta en fuentes modernas de epidemiología, Snow registró 1263 muertes entre 40046 viviendas abastecidas por Southwark and Vauxhall, frente a 98 muertes entre 26107 viviendas abastecidas por Lambeth. Las tasas correspondientes fueron 315 y 37 muertes por cada 10000 viviendas. Aun así, se subraya que la asignación por compañía no fue aleatoria formalmente y que hubo incertidumbres de medición.

Por eso, la analogía a agentes sirve para ordenar prioridades, no para probar equivalencias automáticas. La lección operativa es exigir que la intención y sus condiciones se conserven como artefacto verificable cuando el proceso se vuelve más completo y más “ejecutable”.

## 12:53 · Síntesis, pregunta y CTA

Si algo me deja esta historia es que una luz verde no basta. Podemos tener un proceso que “termina” y aun así perder la pregunta correcta, especialmente cuando hay reglas consecuentes abiertas o cuando se reutiliza memoria sin transportar un contrato legible de intención y restricciones.

La verificación, si queremos que sea humana de verdad, debe responder: ¿qué parte del objetivo viaja con el artefacto que se ejecuta y se aprueba? Si te gustó este tipo de razonamiento aplicado a ciencia y salud, suscríbete. Y la próxima vez que veas un informe que “resuelve todo”, pregunta también: ¿qué se suponía fijo y qué quedó implícito?
