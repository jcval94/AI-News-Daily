# Bitácora · C-MEDIA-01

## 25 de diciembre de 2026

| Hora CDMX | Qué | Resultado |
|---|---|---|
| 01:05 | Estado de los PR | #115 ya estaba integrado. #117 `df41ecad` en borrador, #120 `3ab46fc3` abierto, #133 `2d0ca716` en borrador, #138 `05469ae0` abierto, harness-video #31 `e61acea7` abierto |
| 01:06 | Salida a Commons, Archive, Openverse, NASA, LoC, Freesound y otros 7 | Rechazada por la red del entorno. GitHub y PyPI sí responden |
| 01:07 | `harness.selftest` y `candidate_selftest` del laboratorio | Pasan |
| 01:07 | Inicio registrado en DataCollectionMov #65 | Hecho |
| 01:08 | Comprobación de hechos dudosos, 6 búsquedas web | Correcciones en `oracle/constraints.json` |
| 01:18 | Guion, plan, respuestas y protocolo congelados | Commit `e9d0c5b` |
| 01:19 | Crear el workflow manual en GitHub Actions | **Bloqueado** por el modo automático («acceso no autorizado»). No se creó nada y no se buscó otra vía |
| 01:26 | Métricas, galería y originales | Pruebas en verde. Las notas sobreviven a cerrar y abrir Chrome |
| 01:44 | JC autoriza el workflow y la rama pública de datos | Desbloqueado |
| 02:26 a 04:10 | Piloto de 5 casos y los 26 (`51755043666`, `51756596177`) | 24 casos completos. s03 y s24 agotaron el tiempo. Un piloto anterior, `51750621929`, lo cancelé yo porque s02 se atoró |
| 04:11 a 04:46 | Repetición de s03 y s24 (`51768420720`) | Bien, pero s03 salió pobre: Openverse pidió esperar y mi código rechazaba los `.ogv` sin fps |
| 04:47 a 05:05 | Exploración manual, solo listas (`51772858915`) | Sin descargas |
| 05:07 a 05:50 | Segunda pasada, elegida a mano (`51775304314`, `51777586106`) | Encontré que mi código reutilizaba nombres y pisó 10 archivos |
| 05:48 a 06:37 | Reparación, repetición de s03 y últimas elecciones (7 ejecuciones) | 228 archivos coinciden con su ficha. Una ejecución falló al instalar FFmpeg; se repitió |
| 06:38 | Retiro 4 recursos con derechos en duda de la rama de datos | Queda su ficha y el motivo. Siguen en el historial de esa rama |
| 06:41 | Galería y ZIP probados en Chrome con los archivos reales | 106 imágenes, 36 videos y 26 audios abren. Las notas sobreviven a cerrar y abrir |
| 12:12 | JC revisa: bien para lo general, «malísimo» para lo específico | Segunda ronda, con la regla «la cosa misma o nada» |
| 12:22 a 13:00 | Búsqueda por identidad en 18 casos (`51828522591`, `51830187330`) | Foto de Khan Baba, videos de Mr Bean, módem de 56k |
| 12:40 a 13:07 | Navegador: episodios oficiales de Yu-Gi-Oh!, RFE/RL y YouTube con filtro Creative Commons | Minutos de Air Neos y del Mago del Tiempo. 13 enlaces con licencia abierta |
| 13:09 a 13:26 | Segunda pasada con la frase dentro del video (`51834190437`) | Mr Bean al volante del Mini, la nube del Santa Helena, el lago Nyos |
| 13:30 | Retiro 3 archivos de la rama de datos: una foto de otra foto y dos fragmentos de película | Queda su ficha y el motivo. Siguen en el historial de esa rama |
| 13:33 | Galería y ZIP probados en Chrome | Abren los 78 archivos y sus hojas de evidencia. Las notas sobreviven a cerrar y abrir |

Las horas son de los registros de GitHub, en hora de la Ciudad de México.

## Cambios después del piloto

Guion, plan, respuestas y umbrales no cambiaron. Sí cambió el código, y está en `FREEZE.json`:

- Límites de tiempo por fotograma, audio y caso.
- Un segmento debe durar 4 s o más.
- Lo que se declara falso en su título ya no se acepta (el primer módem elegido se llamaba «Fake dial-up modem sound»).
- «Ocupado» se reintenta en vez de contarse como vacío.
- Tras el recorrido completo: `.ogv` sin fps, y pausa a un proveedor que pide esperar.

s03 y s24 corrieron con el código más nuevo; los otros 24, con el anterior.

## Capacidades aplicadas, en orden

| # | Capacidad | Entrada | Salida |
|---|---|---|---|
| 1 | Router y catálogo de DataCollectionMov | Encargo | Orden de lectura y papeles existentes |
| 2 | Capítulos y partes | — | Consultadas. No aplican: son 26 escenas sueltas |
| 3 | Skill `guion`, versión de DataCollectionMov | `script.md` | `script.json`, contrato T13 válido |
| 4 | Lenguaje de los datos, visualización científica | — | No aplican: ninguna escena trae datos que graficar |
| 5 | Sincronía de #120, solo la regla | Frase y velocidad | Segundo de entrada de cada momento. No se copió código: el PR sigue abierto |
| 6 | Mapa de #117, solo la estructura | — | Papel, alternativa y restricciones por momento |
| 7 | Etapa A del laboratorio: contratos y `evaluate_planner` | Plan | 26 de 26 cumplen el contrato |
| 8 | Adaptadores de imagen y video, `licenses`, `media_pool.normalized_license` | Consultas | 1,319 consultas, 429 archivos intentados |
| 9 | T06, T12 y T13, sin cambios | 82 visuales colocados | T12 aprueba 57. T13 arma el paquete con 0 listos, porque nadie dio permiso |
| 10 | Primer espectador, solo la prueba de lectura | Imagen y frase, sin título | `review/first_viewer.json`: 55 se entienden solos, 27 piden rótulo |
| 11 | `planear-montaje` | — | No se ejecutó: fuera de alcance. Recibiría `placements` |

## Dónde dependí de mi propio razonamiento

- Escribí el guion, las respuestas y el plan. El 26 de 26 comprueba formato y coherencia, no comprensión independiente.
- Las consultas B, C y E las propuse yo, no un planificador automático.
- Los veredictos, la segunda pasada y la colocación son míos. En audio decidí por ficha, etiquetas y espectrograma, sin escuchar.

## Lo que corregí tras la revisión de JC

- El informe decía que para los personajes no había nada que buscar. Era falso: el error estaba en mis consultas.
- La primera ronda premiaba llenar huecos. Ahora un hueco vacío es un resultado válido.
- `finish` y `run_case` no cambiaron. Lo nuevo vive en `identity`, `moment` y `second`, para que los números de la primera ronda se puedan repetir.

## Correcciones a los casos

- **Khan Baba** es una persona real de Mardan, no un personaje. Sus récords son declaraciones suyas.
- **Lago Nyos** no explotó: fue una erupción límnica. No se conocen imágenes del momento.
- **The Witch** no fue la primera computadora: es la digital original más antigua que todavía funciona.
- **Ave lira:** las grabaciones conocidas de motosierra son de aves en cautiverio.
- **Concorde:** último vuelo comercial el 24 de octubre de 2003; último vuelo de todos, el 26 de noviembre.
- **Fairbanks:** Bob Ross estuvo en la base Eielson, a unos 40 km de la ciudad, desde 1963.
- **La Ciotat:** la película es muda; cualquier sonido es añadido.
