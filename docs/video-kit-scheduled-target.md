# Fecha objetivo del Video Kit programado

El workflow sigue programado martes y viernes 09:00 de Ciudad de México.
[GitHub documenta](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
que los eventos programados pueden demorar y que el cron original está en
`github.event.schedule`.
El problema observado en el run [46886511570](https://github.com/jcval94/AI-News-Daily/actions/runs/46886511570/job/143479005939)
es que un evento programado ejecutado el miércoles 2 de diciembre de 2026
tomó ese miércoles como fecha objetivo. El cálculo de la ventana y el reporte
fallaron antes de cualquier llamada al modelo. Ese log no registraba cuál de
los dos cron disparó el evento.

- Se toma el cron exacto de GitHub (sólo los dos conocidos) y el `created_at`
  original del run, incluso para reintentos. Se resuelve únicamente la
  ocurrencia nominal más reciente de **ese** cron, con tolerancia de 30 horas.
  Si el evento del ejemplo fue el cron del martes, resuelve 2026-12-01.
- Si falta el cron, sólo se permite resolver en martes/viernes respaldado por
  el timestamp original. Si falta el timestamp, sólo se admite la primera
  ejecución con cron reconocido y aún en su mismo día local; no hay recuperación
  cruzando medianoche sin metadata original. Metadata inválida o ambigua
  termina sin llamar al modelo.
- Para corridas programadas, se consulta la rama remota antes de generar.
  Un episodio ya presente (carpeta canónica de scripts o multimedia) se omite.
  La rama se comprueba otra vez tras la actualización previa a la promoción:
  si llegó una versión canónica durante el run, se conserva el intento aislado
  y no se sobreescribe la publicación. El push sigue sin fuerza.
- Fecha inválida o episodio ya presente producen un artefacto diagnóstico
  separado (`video-kit-date-diagnostic-<run>-<attempt>`) y un resumen del job.
  Una fecha válida incluye `target-date.json` en su artefacto habitual.
- La ejecución manual mantiene `recent_window` para cualquier fecha válida;
  seleccionar `scheduled_window` manualmente exige martes o viernes.

No cambia el cron, el umbral de cobertura, criterios editoriales ni la ruta
de publicación. Tampoco rellena eventos que GitHub nunca haya entregado.
