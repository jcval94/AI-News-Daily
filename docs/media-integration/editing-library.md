# Biblioteca de edición (índice local, sin descargas)

Para preparar un episodio aprobado en DaVinci Resolve, el índice complementa el
OTIO y el Review Hub. No genera un timeline nuevo ni sustituye el gate de
grabación. Lee el `edit_manifest.json`, el manifiesto físico `manifest.json`
y `credits.json` de la **misma** carpeta, comprueba que cada archivo existe,
lo decodifica, registra su SHA-256 y lo cruza con su cue, fuente y licencia.

```bash
python -m pipeline.editing_library \
  --episode-dir multimedia/2026-09-25 \
  --output-dir /tmp/ai-news-2026-09-25-library
```

Ejecutar desde la raíz del repositorio, con su entorno de Python 3.12+, Pillow,
FFmpeg y ffprobe. Elegir una carpeta de salida nueva y fuera del episodio.
El resultado es un `index.html` en español, `cues.csv` para edición y
`library.json` para auditoría. El índice solo enlaza fichas de origen y conserva
rutas relativas; **no copia archivos de medios**. Para editar, usar los
originales de la carpeta del episodio, seguir las condiciones de la licencia y
separar el audio de la fuente si no está autorizado. La clasificación de medios
no afirma que el clip demuestre por sí mismo un hecho ni autoriza publicación.
Los cues conservan sus tiempos estimados, no son posiciones finales de montaje.

| Estado | Uso |
| --- | --- |
| `READY_FOR_LOCAL_EDIT` | Existe y decodifica; los créditos, la política de licencia, las propiedades técnicas y el uso previsto en el cue no tienen reparos detectados. Aún requiere una decisión editorial y respetar la licencia. |
| `REVIEW` | Archivo disponible con algo por resolver: stock asignado a evidencia, procedencia, licencia/créditos, resolución, placeholder o bloqueo del manifiesto. |
| `MISSING_OR_BROKEN` | No hay archivo asignado, no es local/seguro, no decodifica, el hash no concuerda o no alcanza la duración exigida. |

Los medios de contexto no se convierten en evidencia por tener una URL o por
estar vinculados a un bloque del guion. La distinción entre stock y candidato
documental usa el vínculo exacto registrado por el pool, cuando existe. El
reporte también señala archivos sin cue y repetición binaria; permite decidir
qué adquirir, sustituir o producir sin rebajar ningún gate.

## Cobertura y variedad

El reporte separa archivos únicos (por SHA-256), clips de video, clips en
los primeros 20 segundos y segundos planeados cubiertos por material listo.
Dos cues con el mismo segmento temporal no inflan el porcentaje. Además,
enumera qué secciones y cues ligados a evidencia se beneficiarían de una
búsqueda documental u otra producción original. Los objetivos orientativos
por defecto son 30 archivos únicos, 10 videos, 4 videos de apertura, 70% de
los segundos planeados cubiertos y 1 cue con candidato documental listo.

El argumento para cambiar cada objetivo es opcional. Por ejemplo:

```bash
python -m pipeline.editing_library --episode-dir multimedia/2026-09-25 \
  --output-dir /tmp/ai-news-2026-09-25-variedad \
  --target-unique-ready-assets 35 --target-planned-coverage-percent 75
```

Las brechas nunca cambian una clasificación, una aprobación ni un workflow;
no son una orden de rellenar con stock para cumplir la cuota.

## Referencia histórica del 25 de septiembre de 2026 (anterior a T06)

El guion aprobado pregunta quién responde cuando un agente actúa sin una
persona presente. En el checkout canónico se verificaron 53 archivos físicos
para 54 cues: 24 listos para considerar en edición local, 29 por revisar y uno
sin asignar. En 26 cues ligados a evidencia no se verificó material documental
(la mayoría son imágenes de laboratorio genéricas) y siete archivos son
placeholders; los dos motivos se pueden solapar. No se detectaron archivos
binarios repetidos. Esto permite distinguir cantidad de descargas de cobertura
editorial sin modificar la producción ni redistribuir stock. Los 24 archivos listos
son 9 videos y 15 imágenes; 5 videos cubren 16.5 s de la apertura. En todo
el ensayo, 99.9 de 233.1 segundos de cues planeados están cubiertos
(42.86%); la meta orientativa de 70% no se alcanzó.

```bash
python -m unittest discover -s tests -p test_editing_library.py -v
```

## Verificación local por escena (T06)

El índice cruza cada `timeline[].media.file` con una fila física y un crédito por
`file`. Una clave repetida no selecciona arbitrariamente la primera copia.
Los identificadores y tiempos declarados deben concordar. Si se repiten los
bytes entre cues, incluso con otra ruta, **todos** los usos se señalan con
`duplicate_physical_media` y se excluyen de los segundos listos. Una repetición
deliberada también requiere revisión. Los códigos por cue están en `problems`
en JSON y CSV y se muestran en HTML.

- Cada SHA-256 o `rendition_id` declarado se contrasta con los bytes. Para
  registros históricos sin hash se calcula la huella actual sin afirmar que
  sea idéntica a una versión anterior.
- Pillow comprueba y abre los píxeles. FFmpeg decodifica la primera pista de
  video sin carátulas ni audio. La duración debe cubrir el desplazamiento
  original más el cue. Un fallo o tiempo agotado bloquea el archivo. Usar
  FFmpeg con soporte para `-fps_mode passthrough`.
- Se exige fuente HTTPS, proveedor, licencia reconocida, validación positiva
  en el manifiesto y crédito coincidente. Las licencias que exigen atribución
  requieren autor y marca explícita en el crédito. Los errores históricos de
  búsqueda pueden preceder a una descarga correcta. Los bloqueos explícitos
  del editor sí impiden el estado listo.
- Un rol `evidence` o una sección con `evidence_ids` exige procedencia
  `exact` con `source_asset_id`. El stock declarado y los medios de Pexels,
  Pixabay o Unsplash siguen siendo contextuales incluso con esa etiqueta.
  El vínculo documental es candidato a revisión humana. El índice no verifica
  el contenido de las páginas ni concede permisos de publicación.

En `library.json`, `coverage.intervals` contiene uniones de intervalos
[inicio, fin) en segundos para `planned`, `ready`, `context_ready`,
`evidence_planned` y `evidence_ready`. Las categorías pueden coincidir en
tiempo. Usar la unión global para el total. Por ejemplo, con contexto listo
de 0 a 6 s, evidencia documental de 2 a 5 s y stock rechazado como evidencia
de 4 a 8 s, hay **6 de 8 s** listos y **3 de 6 s** documentales. El stock
sigue figurando como pendiente aunque se solape con otro recurso listo.

La prueba de video crea un MP4 temporal con 1 s de imagen y 4 s de audio.
Un cue de 3 s falla. Uno de 0.75 s cabe con desplazamiento de 0.25 s y
falla con 0.26 s. Ejecutar con FFmpeg y ffprobe instalados para incluirla.

```bash
python -m unittest discover -s tests -p test_editing_library.py -v
python -m unittest discover -s tests -p test_editing_library.py -k video_duration -v
```


## Exportación al contrato audiovisual compartido

Consulta [el exportador portable T12](video-contract-export.md) para crear un paquete privado ligado al guion, con permisos explícitos y hashes verificados.
