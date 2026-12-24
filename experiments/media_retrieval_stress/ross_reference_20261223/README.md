# Bob Ross · prueba de búsqueda audiovisual (23 dic 2026)

**Benchmark de referencias reales, 15 casos × 2 formatos.** No es fase B de T20, ni kit de edición, ni permiso de uso, ni nueva investigación científica. Se leyó el preflight de [T20 #133](https://github.com/jcval94/AI-News-Daily/pull/133), el estado bloqueado de [T19 #71](https://github.com/jcval94/DataCollectionMov/pull/71) y [la evidencia J32](https://github.com/jcval94/DataCollectionMov/tree/main/discovery_labs/episodes/bob-ross/research/j32). No se modifica ninguna de esas ramas. No se utilizó ni versionó guion privado, atlas, valoraciones ni imágenes/sonido/video de terceros. Cero solicitudes pagadas, cero bytes de medios adquiridos (sólo páginas/JSON y HEAD). Inicio 18:14 CDMX, prueba 18:16–18:19 CDMX.

## Marcador estricto

| Etapa | Imágenes | Videos |
|---|---:|---:|
| Referencia específica localizada por texto/catálogo | **14/15** | **14/15** |
| Dimensiones conocidas ≥720 en lado corto + HEAD 200 + licencia reconocida por filtro del repositorio, **candidatos** | **3/15** | **1/15** |
| Archivos decodificados / listos para editar / autorizados | 0/15 | 0/15 |

Identidad específica por metadatos, no comprobación de fotograma, acceso de reproducción desde México ni inspección del archivo. Los 3 candidatos imagen son retrato c. 1985, foto de Alaska (revisión histórica) y Denali; los dos primeros tienen PD-US, no autorización territorial automática. Denali CC BY-SA 3.0; video Denali es visualización de terreno, no grabación histórica, CC BY 4.0 y crédito cartográfico OSM. El tamaño original del video de terreno es ~100.62 MiB, por encima de una fracción razonable del presupuesto global 128 MiB; usar derivado legítimo cuando proceda. El filtro del repo acepta etiquetas de licencia; no certifica una autorización legal ni un resultado. No se puede marcar edit_ready sin inspección física/visual, derechos aplicables, fragmento útil y gate de guion.

**Qué falta:** imagen aislada inequívoca de Peapod (sin confundir con Jr. o una ilustración); filmación histórica de Ross pintando durante su etapa militar. La entrevista PBS sobre óleos de Alaska de los años 70 es un sustituto documental, pero no la filmación de Ross trabajando de entonces. No se otorgan puntos por sustituciones o por material generado.

## Hallazgos útiles para la herramienta

- Reutilizar un índice exacto por temporada/episodio antes de búsquedas genéricas: [CSV de jwilber](https://github.com/jwilber/Bob_Ross_Paintings/blob/master/data/bob_ross_paintings.csv) aporta URL de imagen y YouTube. Se confirmó el título S/E en TwoInchBrush para ocho páginas; 9/9 URLs de WebP devolvieron HTTP 200 a HEAD (incluidos 2 de control). Las cabeceras no demuestran resolución; pesan 6–30 KB, no asumir 720. Las obras tienen derechos pendientes; una versión de catálogo no certifica lienzo físico. Ejemplo: R08 es Steve Ross.
- Commons automático: tres consultas reales con el adaptador actual. Denali devolvió 15 resultados, Bob Ross Alaska painting y Campfire Bob Ross dieron error de API. La ruta de resolución a título exacto recuperó 4/4 metadatos y 4/4 HEAD 200. Internet Archive: Campfire devuelve 1 registro con licencia desconocida; Peapod y Alaska Air Force cero. **2/6 consultas de adaptadores devolvieron resultados**, no es 28/30 acierto del pipeline: el resto se encontró con catálogo y búsqueda documental dirigida. No se evaluó el modelo semántico ni YouTube Data API; no hay créditos o disponibilidad asumidos.
- Caso adversarial real: [foto Ross en Fairbanks](https://commons.wikimedia.org/wiki/File:Bob_Ross_Alaska_Painting.jpg). El original de la página actual está recortado a 974×609. El historial de revisión 2023-04-17 conserva 1003×857 y ambos HEAD dieron 200. Guardar versión y dimensiones comprobadas de cada candidato; preferir revisión anterior si legítima. No usar la foto militar mal identificada retirada por VA.
- Fuente de fecha/identidad: [BR24](https://www.br.de/nachrichten/kultur/413-000-euro-niederbayer-ersteigert-bob-ross-gemaelde,VcwyNV7) ofrece imagen y video de la subasta misma; la emisión S7E8 y la imagen del lienzo no son evidencia de ese evento.
- PBS y Alexander Art ofrecen referencias originales por título; no se jugaron ni descargaron emisiones, no se localizaron timestamps. No convertir la disponibilidad de una referencia o streaming en permiso. Buscar con identificador exacto, después medir tamaño/resolución/versión, después verificar permisos, y sólo después adquirir/inspeccionar y asignar. Para archivos que nunca puedan reutilizarse, esquema original o texto con fuente, sin usar stock para reemplazar evidencia.

## 15 pares de referencias

| Caso | Imagen (referencia) | Video (referencia) | Motivo de uso y límite |
|---|---|---|---|
| R01 Retrato histórico de Bob Ross | [Localizada](https://commons.wikimedia.org/wiki/File:Bob_Ross_circa_1985.jpg) | [Localizada](https://www.pbs.org/video/the-bob-ross-experience-tm29yh/) | Introducción humana, distinguir documental y grabación histórica. |
| R02 Ross pintando durante su servicio en Alaska, años 70 | [Localizada](https://commons.wikimedia.org/wiki/File:Bob_Ross_Alaska_Painting.jpg) | **No localizada** ([alternativa](https://video.alaskapublic.org/video/appraisal-bob-ross-alaskan-oil-paintings-ca-1970-xg4ht0/)) | Contrastar imagen de su vida militar con obra posterior; no usar archivo de otro militar. |
| R03 Denali, paisaje geográfico real | [Localizada](https://commons.wikimedia.org/wiki/File:Denali_(Mt_McKinley).jpg) | [Localizada](https://commons.wikimedia.org/wiki/File:Denali_orbit_with_path_names,_PeakNav_3D_terrain_render.webm) | Contexto geográfico, distinguir render de cámara. |
| R04 William (Bill) Alexander demostrando la técnica | [Localizada](https://www.alexanderart.com/about//the-bill-alexander-story-becoming-a-happy-painter) | [Localizada](https://www.alexanderart.com/go/bill-s-paint) | Establecer influencia, no sustituir por un pintor genérico. |
| R05 Ross con Peapod, la ardilla real (no Junior ni dibujo) | **No localizada** ([alternativa](https://www.pbs.org/video/evergreen-valley-mm1vdw/)) | [Localizada](https://www.pbs.org/video/evergreen-valley-mm1vdw/) | Contraste de naturaleza, cuidado y vida silvestre. |
| R06 Campfire | [Localizada](https://www.twoinchbrush.com/painting/campfire) | [Localizada](https://www.youtube.com/watch?v=L5bXkI0-pEg) | S03E10; APT describe vaquero; no minuto exacto. |
| R07 Morning Walk | [Localizada](https://www.twoinchbrush.com/painting/morning-walk) | [Localizada](https://www.youtube.com/watch?v=pSvgNkQdR2Y) | S17E11; ficha PERSON=0 y reportaje de caminantes; no recodificación. |
| R08 Mountain Lake Falls | [Localizada](https://www.twoinchbrush.com/painting/mountain-lake-falls) | [Localizada](https://www.youtube.com/watch?v=dNEp3hoHSDI) | S29E06; invitado Steve acreditado por APT, no Bob. |
| R09 Night Light | [Localizada](https://www.twoinchbrush.com/painting/night-light) | [Localizada](https://www.youtube.com/watch?v=l141Y0x8om0) | S03E08; faro único anotado. |
| R10 Rowboat on the Beach | [Localizada](https://www.twoinchbrush.com/painting/rowboat-on-the-beach) | [Localizada](https://www.youtube.com/watch?v=hfvhXOvg43w) | S24E10; ranking depende de método. |
| R11 Winter Moon | [Localizada](https://www.twoinchbrush.com/painting/winter-moon) | [Localizada](https://www.youtube.com/watch?v=loAzRUzx1wI) | S01E06; un extremo de representación PCA. |
| R12 Crimson Tide | [Localizada](https://www.twoinchbrush.com/painting/crimson-tide) | [Localizada](https://www.youtube.com/watch?v=Y7SDU4i6Fco) | S23E12; otro extremo de representación PCA. |
| R13 Subasta de Mountain Splendor (5 dic 2026, no simplemente el cuadro) | [Localizada](https://www.br.de/nachrichten/kultur/413-000-euro-niederbayer-ersteigert-bob-ross-gemaelde,VcwyNV7) | [Localizada](https://www.br.de/nachrichten/kultur/413-000-euro-niederbayer-ersteigert-bob-ross-gemaelde,VcwyNV7) | Remate 320 mil EUR y total aproximado 413 mil; no prueba causalidad IA. |
| R14 On a Clear Day: originales físicos distintos / emisión S14E08 | [Localizada](https://www.americanhistory.si.edu/collections/object/nmah_1934709) | [Localizada](https://www.youtube.com/watch?v=e63Cgln6Yag) | Mostrar cómo un episodio y un lienzo no son la misma unidad. |
| R15 Nicholas Hankins y la continuación de 2024 | [Localizada](https://www.kqed.org/arts/13957624/bob-ross-joy-of-painting-nicholas-hankins-new-series-pbs-streaming) | [Localizada](https://www.pbs.org/video/misty-mountain-morning-aE7o4B/) | Revelación histórica 2024; no confundir emisión y original. |

Todos los localizadores precisos, alternativas, estado de licencia, metadatos y limitaciones están en [cases.json](cases.json). [Metadatos y HEAD](commons_exact.json), [historial de revisión](alaska_versions.json), [consultas de adaptadores y 9 HEAD](probe_results.json). No usar el enlace de una plataforma como URL de descarga.

## Reproducibilidad

Fuente de los adaptadores y filtro de licencia: commit `477412cf3045893bd7f0ff288cc3c17e549dd9a1` del repositorio. Se recuperaron los archivos exactos `pipeline/media_sources/image_search/sources.py`, `pipeline/media_sources/video_search/providers.py`, `pipeline/media_sources/video_search/plan.py`, `pipeline/licenses.py` mediante el conector y se probaron en copia aislada Linux / Python 3.12.16, sin claves ni modelo. Tres pruebas en línea usan sólo APIs públicas de metadatos y HEAD; el proveedor puede cambiar. Las salidas congeladas preservan los fallos, no se reemplazan con un rerun. No activar `archive_media` ni materialización.

Desde raíz del repositorio en una copia de la rama:

```sh
python -B experiments/media_retrieval_stress/ross_reference_20261223/check.py
python -B -m unittest discover -s experiments/media_retrieval_stress/ross_reference_20261223 -p 'test_*.py' -v
# Opcional: red, cero descargas de medios, escribir stdout en un directorio nuevo.
python -B -m experiments.media_retrieval_stress.ross_reference_20261223.probe > /tmp/ross-probe-new.json
python -B -m experiments.media_retrieval_stress.ross_reference_20261223.commons_exact > /tmp/ross-commons-new.json
python -B -m experiments.media_retrieval_stress.ross_reference_20261223.alaska_versions > /tmp/ross-alaska-new.json
```

Comprobado localmente: validador PASS, 5/5 pruebas incluyendo falsos positivos de aprobación, listo para editar, caso faltante y resolución histórica. No se cambian producción, agentes, CI, triggers, guiones, T19/T20 o aprobaciones. Para T20: una vez STORY_APPROVED, asignar fuentes por cues reales; evaluar rights y adquirir sólo activos autorizados, comprobar resolución, bytes, duración, hash y fragmento; probar contrato T12/T13. La prueba de hoy no equivale a ese Done.
