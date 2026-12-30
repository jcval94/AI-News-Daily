# Un solo guion: Discovery Labs → AI News

**Piloto privado de evaluación.** La receta está en
[DataCollectionMov](https://github.com/jcval94/DataCollectionMov/tree/4dcf06a0b7be7bc537499f9c99a11e57c7a5c3ff/discovery_labs/packages/guion),
no en una nueva copia de la skill. No hay cron adicional. Los martes y viernes siguen sin
cambios hasta que JC valide una prueba real. Este PR no declara una edición aprobada.

## Qué se reaprovecha

1. News sigue resolviendo fechas, seleccionando noticias y referencias, comprobando novedad y
   haciendo el inventario de afirmaciones. El director recibe el oficio de ADL para decidir la
   pregunta, el orden y el cierre. El perfil de voz sigue siendo el de News.
2. Para cada episodio, el adaptador usa fichas.py (validar, ficha, a_markdown, revisar_escena)
   con el plan de News y los ejemplos de movimiento de ADL. Formato video, no episodio científico
   de Ross. El escritor ADL recibe las fichas juntas en **una llamada** para conservar contexto
   y no multiplicar llamadas. No es el modo interactivo siguiente ni una generación por ficha.
   Se conserva el formato de video de News; no se obliga a decir rótulos de partes.
3. Python fija IDs, orden y posición de la memoria principal. El escritor propone texto, visual
   por ID y empaque. Cada refinador recibe únicamente su revisión y su contexto, y responde
   con reemplazos de texto por ID. Sin marcadores libres. Se rechazan IDs ajenos/repetidos,
   omisiones del escritor y párrafos reiterados de 12 palabras o más. Un cambio vacío no
   habilita una iteración adicional. No se llama al escritor anterior como rescate.
4. guion.py revisa, audita cifras y calcula la curva. Los bloqueos, una cifra sin respaldo o la
   ausencia de CTA hablado detienen el piloto. Los avisos de ficha son diagnóstico, no aprobación.
   El juez factual recibe auditoria.md y la memoria seleccionada; el de atención, oficio.md,
   curva y notas. Siguen vigentes SEO, voz, umbrales y reglas de News. Los agentes no pueden
   promover nada. Las observaciones ADL están en execution_trace.json, dentro de la llamada
   correspondiente, con revisión, hash de texto y avisos. Los estados en borrador no reciben
   «verificado» por defecto, incluso si pasa la estructura. Revisarlos antes de considerar el cambio.
5. Producción separa el CTA hablado del último bloque solo si coincide el sufijo exacto.
   El texto completo sigue en la alineación de grabación. Los recursos y la edición son de News.

## Repetir gratis, sin credenciales

Linux, Python 3.12, Git. Desde la raíz de AI-News-Daily en un entorno virtual limpio:

```sh
python -m pip install -c requirements.lock .
git clone --filter=blob:none --no-checkout https://github.com/jcval94/DataCollectionMov.git ../adl-news
git -C ../adl-news sparse-checkout set discovery_labs/packages/guion discovery_labs/episodes/bob-ross/storytelling/fec01
git -C ../adl-news checkout --detach 4dcf06a0b7be7bc537499f9c99a11e57c7a5c3ff
python -m pipeline.adl_replay ../adl-news .pipeline-runs/pilot-29
TEST_ADL_ROOT=../adl-news python -m unittest discover -s tests -p test_adl_pilot.py -v
```

Usar una salida nueva. No modificar el checkout de ADL. Actualizar la revisión en el adaptador,
los dos workflows y esta guía juntos, tras revisión de cambios y pruebas. Sin acceso al repo
público, usar un clon local limpio de ese SHA; no aceptar sustituciones silenciosas.

### Bitácora · 30 dic 2026

[Edición del 29](https://github.com/jcval94/AI-News-Daily/actions/runs/52620529523),
[diagnóstico original](https://github.com/jcval94/AI-News-Daily/actions/runs/52620529523/artifacts/18185604011)
SHA-256 d52210952e825b0bb56a5393efa5ab2e66d53b91e0ff7d880e91584c635a9331.
El antiguo escritor repitió el cierre y el refinador duplicó tres marcadores; el día 25
faltaron tres. La prueba reproduce estas clases de error, no la respuesta perdida del refinador.

En evals/adl/inputs.json se conserva la selección por ID y localizador, las dos fuentes
del plan, el ledger y la memoria; se adaptaron la pregunta, escena ficticia, duración y arco.
candidate.json es una versión escrita por Jake para probar la integración, no una salida de
la API. No usa las notas del borrador rechazado. JC-002: una respuesta incompleta provoca
la pregunta siguiente. JC-001: primero el contraste entre dos frascos y después el indicador.
El recibo es una propuesta imaginaria. No atribuir al estudio hallazgos sobre lentes.
Contrastes: [tribunal, medida provisional](https://www.rechtspraak.nl/organisatie-en-contact/organisatie/rechtbanken/rechtbank-amsterdam/nieuws/2026/12/verkoop-meta-bril-in-nederland-verboden),
[preprint, evaluación acotada](https://arxiv.org/abs/2612.41276),
[OMS, indicador térmico](https://www.who.int/publications/m/item/vaccine-vial-monitor).

Primer intento: la separación del CTA rompía el emparejamiento con el texto íntegro.
Con la corrección: 8 fichas sin correcciones locales, 531 segundos estimados a 2.5 palabras/s,
14 tomas que reconstruyen la narración, un CTA propio y teleprompter. GO estructural, no editorial.
Tres afirmaciones agrupadas permanecen en revisión. La curva advierte intervalos largos sin
enganche marcado; escuchar en especial el paso de las alertas al frasco. El ensayo automatizado
de run_hardened sustituye el proveedor por respuestas de prueba con jueces negativos y comprueba
que no salga multimedia. No es una medición de calidad, coste ni aprobación del modelo.

## Activar una sola prueba real, únicamente con permiso de gasto

En Build AI News Video Kit, seleccionar la rama revisada y workflow_dispatch,
discovery_pilot=true, target_date=2026-12-29, source_mode=scheduled_window,
download_multimedia=false, media_retrieval_mode=off, promote_approved=false.
Se requieren Actions write y el secreto existente OPENAI_API_KEY de News. El piloto fuerza
sin promoción, sin adquisición densa ni búsqueda en YouTube. Puede consumir tokens de selección,
redacción, corrección y jueces. No tiene un tope monetario propio. No ejecutar en paralelo con
el cron ni afirmar que una corrida verde equivale a aprobación. Inspeccionar estado final,
traza, costes, guion completo, una sola invitación, fuentes y revisión humana.

**Cambio posterior en PR separado:** solo con evaluación real satisfactoria y visto bueno
de JC, dirigir el único cron a ADL, manteniendo descarga y promoción bajo sus controles
habituales, y retirar la ruta vieja de producción. Hasta entonces revertir el ensayo es
simplemente no seleccionar discovery_pilot y no definir NEWS_ADL_ROOT. No se modifican
ingesta diaria, archivos canónicos, pagos, tareas de Ross ni publicación de YouTube.

## Prueba única con proveedor · 30 dic 2026 · NO migrar todavía

[Corrida 52837954234](https://github.com/jcval94/AI-News-Daily/actions/runs/52837954234)
sobre 01aa4ed, con la ventana del 25 al 28 de diciembre. El piloto se lanzó en una rama
aislada con permisos de lectura y sin promoción. El [diagnóstico de siete días](https://github.com/jcval94/AI-News-Daily/actions/runs/52837954234/artifacts/18275549791)
registró selección, plan y escritor ADL. Estas tres etapas registraron 100 946 tokens de entrada y
4 926 de salida. Con config/cost_rates.json: USD 0.02635 estimados antes de caché, sin
la sonda de disponibilidad ni confirmación de factura. No se repitió la generación.

El modelo eligió comentarios de IA sobre ensayos, no las gafas del piloto local. Las dos versiones no
son una comparación ciega. El escritor devolvió cinco escenas de desarrollo y cierre; la escena
inicial absorbió el arranque y faltó el campo opening. ValueError: missing scene. Duración estimada
del texto devuelto: 404 s, por debajo de 420. El plan decía Ana, la voz Lucía. No llegó a los jueces:
no hay nota, multimedia, aprobación ni publicación.

Problema independiente: evidence y claim_ledger coincidían entre sí en el índice 4, pero la
fuente seleccionada 4 era [auditoría de agentes](https://arxiv.org/abs/2612.41276) y el dato
216/808 corresponde a la [selección 1, ensayos](https://arxiv.org/abs/2612.40355).
No sustituir el vínculo automáticamente ni afirmar que el estudio midió perjuicios en notas.

### Corrección de esta rama, solo validada sin consumo

- Cada respuesta de escritura tiene propiedades obligatorias (opening, beat_1 … beat_N y
  synthesis) generadas desde el plan. Las posiciones se vinculan en Python con los IDs de News,
  no con IDs reproducidos por el modelo. La salida de los refinadores no cambia. No se rellena
  una apertura ausente a partir de otra escena.
- Antes de escribir, se contrastan cantidades enteras de tres o más cifras en supported_facts
  contra título, resumen y fecha de la fuente seleccionada. No se consulta el comentario
  editorial como evidencia. Inconsistencia = detener, no reasignar. Este filtro no prueba
  significado, cantidades escritas en letras ni que las unidades o atribuciones sean correctas.
- Reproducción con el diagnóstico: el índice 4 quedó bloqueado por 216 y 808; el control con
  índice 1 superó ese filtro. Sin opening se rechazó el objeto, como se esperaba. Las pruebas
  incluyen un caso mínimo independiente del ZIP. Permanecen pendientes identidad narrativa,
  longitud y desempeño ante el proveedor. La prueba sintética de jueces negativos sigue siendo
  una prueba de aislamiento, no una revisión editorial del guion real.
- No volver a llamar al proveedor ni integrar por inercia: actualizar el PR principal puede
  activar otra regresión de pago del proceso anterior. La ruta programada no cambia.
