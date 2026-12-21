# T12 · Exportar biblioteca de edición privada

El exportador optativo lee la carpeta de episodio mediante build_library (T06), un script T13 y un registro de decisiones explícitas de uso local. No cambia el productor, los workflows, los manifiestos canónicos ni el índice anterior. No realiza búsquedas, descargas, generación de medios ni llamadas a IA. Los activos listos se copian a una carpeta nueva de revisión privada; no se publica nada.

## Uso

Desde la raíz de AI-News-Daily, con entorno existente Python 3.12+, Pillow, ffprobe y FFmpeg:

```sh
python -m pipeline.export_video_contract --episode-dir multimedia/2026-09-25 --script working/script.json --decisions working/decisions.json --output-dir review/portable-episode
python pipeline/video_contract_v1/validate.py review/portable-episode/script.json --media review/portable-episode/media.json --mode draft
python pipeline/video_contract_v1/validate.py review/portable-episode/script.json --media review/portable-episode/media.json --mode edit
```

La exportación en borrador puede completarse con pendientes. El modo edit exige que los cues obligatorios se resuelvan. Los directorios de revisión y decisiones reales son privados y quedan fuera de Git. No subir archivos personales, medios ni registros de permisos privados. El destino debe ser nuevo y estar fuera del episodio, nunca se sobrescribe. Se escribe primero en un directorio temporal vecino y se comprueba el paquete antes de entregarlo.

## Registro de decisiones

Las decisiones de uso local son entradas del responsable de derechos/editorial. No son inferidas por el exportador ni por una llamada de IA. Ejemplo ilustrativo de estructura (el hash de ejemplo **no** corresponde a un activo real):

```json
{
  "episode_id": "synthetic",
  "revision": 1,
  "script_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "bindings": [{"cue_id": "cue:1", "library_cue_id": "slot_001"}],
  "decisions": [{
    "cue_id": "cue:1",
    "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "permission": "licensed",
    "audio_use": "mute",
    "source": "https://example.org/fixture",
    "license": "CC0",
    "creator": "Fuente ficticia",
    "documentary_confirmed": true,
    "review_ref": "revision-privada-del-responsable"
  }]
}
```

- Los hashes deben ser los reales de los bytes del script T13 y del archivo local. El registro se invalida al cambiar episodio, revisión o hash del script. Comprueba también fuente, autor, licencia y hash del recurso.
- Si los IDs son iguales, no se necesita una fila de bindings. Si son distintos, declarar explícitamente la asociación uno a uno; no emparejar por texto ni posición. Para evidencia se verifica que evidence_ids coincida con los IDs de evidencia de los claims del guion. Si los sistemas usan IDs diferentes, resolver la correspondencia en el guion/manifiesto antes de exportar. Los cues de biblioteca no ligados se listan como no usados.
- La revisión de fuente confirma identidad, licencia, restricciones y crédito según el uso previsto. La condición READY_FOR_LOCAL_EDIT de T06 es un requisito técnico, no reemplaza estas decisiones. El campo documentary_confirmed solo se acepta para un candidato documental real de T06. Stock no satisface evidencia.
- Usar mute en clip sin autorización de audio; authorized solo cuando la revisión verifica esa pista. En imagen se usa not_applicable. original_offset_seconds se conserva como source_offset_s. El script debe declarar sus cues e intervalos estimados antes de exportar.
- Sin decisión, con permiso incierto o denegado, con derechos incoherentes, con rutas inseguras o con cambio del archivo se deja review/missing o se detiene, nunca se copia ese archivo. El reporte identifica causas. Un gráfico inline del contrato queda para generación local, sin descarga.
- Las decisiones de uso local no autentican la identidad de quien revisó ni otorgan permiso para redistribuir/publicar. RESEARCH_APPROVED y STORY_APPROVED se comprueban separadamente en el expediente.

## Salidas

- script.json copia byte a byte.
- media.json del contrato T13 1.0.0. Rutas POSIX relativas a su propia carpeta. Copias en assets/ con nombres derivados del hash y extensión. Los originales permanecen intactos.
- report.json contiene correspondencia de cue, estado, causa, referencia a decisión, archivo original, atribución, cobertura de cues obligatorios y elementos no usados.
- El paquete puede moverse íntegro a otra carpeta o equipo. Verificar hashes de nuevo antes de consumir. Dos exportaciones equivalentes a carpetas nuevas tienen contenido idéntico. El manifiesto no contiene rutas locales absolutas a los archivos copiados.

La copia fijada de schema.json y validate.py procede del commit a3dddba07ed17a33f98c940b3d820df98d92892e de DataCollectionMov (ver pipeline/video_contract_v1/ORIGIN.md). El exportador valida sus hashes antes de usarla. Actualizar ambas piezas conjuntamente cuando el contrato común cambie.

## Pruebas y límites

```sh
python -m unittest discover -s tests -p test_editing_library.py
python -m unittest discover -s tests -p test_export_video_contract.py
```

Las pruebas crean imágenes y un clip sintético en carpetas temporales. Comprueban traslado, determinismo, permisos, integridad, episodio intacto, ruta externa, enlace obsoleto, desfase de cue, audio y offset. No prueban adquisiciones, validación de hechos de un episodio real, GUI de Resolve ni render final. Costos incrementales de API de las pruebas: cero. La metadata técnica ya inspeccionada por T06 y la revisión explícita deben mantenerse vigentes. El consumidor debe obedecer la política mute y comprobar la sincronía final.
