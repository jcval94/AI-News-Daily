# Informe parcial · C-MEDIA-01

25 de diciembre de 2026. **No hay archivos recuperados todavía.** La búsqueda con red no se ha ejecutado.

| Modalidad | Objetivo | Encontrados | Descargados | Válidos | Exactos | Editables |
|---|---:|---:|---:|---:|---:|---:|
| Videos | 52 | 0 | 0 | 0 | 0 | 0 |
| Audios | 26 | 0 | 0 | 0 | 0 | 0 |
| Imágenes | 52 | 0 | 0 | 0 | 0 | 0 |

Aparte hay 6 originales del laboratorio (4 clips y 2 sonidos). No cuentan en la tabla.

## Qué falta para terminar

Salida de red a los proveedores, por cualquiera de estas vías:

1. Permitir los dominios en la configuración del entorno. Todo corre en local y no se sube ningún medio a GitHub.
2. Autorizar un workflow manual en AI-News-Daily que guarde los resultados en una rama de datos.

Después: piloto de 5 casos, los 26, revisión, métricas y ZIP.

## Hallazgos ya comprobados en el código

Leídos y, donde se indica, ejecutados. Son tareas posteriores: aquí no se toca producción.

1. **Openverse queda fuera de producción por una etiqueta.** Entrega `by 2.0` y el filtro espera `CC BY 2.0`, así que rechaza todo lo CC BY y CC BY-SA (`media_acquisition.py:106`). Ejecutado: `by 2.0` y `by-sa 4.0` devuelven `allowed: False`; solo pasa `cc0`.
2. **Las licencias con enlace traducido se pierden.** `.../by/4.0/deed.es` no se reconoce. Ejecutado.
3. **`archive_media` elige el MP4 más pequeño**, útil para inspeccionar y malo para editar.
4. **No existe búsqueda de audio independiente.** Solo hay catálogo local e inspección. Este laboratorio añade adaptadores para Commons, Openverse (incluye Freesound), Internet Archive y grabaciones de campo de radio aporee.
5. **El contrato de la Etapa A no admite audio**: `media_type` solo acepta `image` y `video`.
6. **`inspect_video` decodifica medio segundo.** Un archivo dañado más adelante pasa. T06 sí lo decodifica completo.

## Bob Ross, FEC01 revisión 2, en modo de planificación

Clasifiqué las 19 escenas del mapa de #117 por lo que necesitan:

| Necesidad | Escenas | ¿Ayuda este buscador? |
|---|---|---|
| Datos propios | tabla, faro, mapa, regla, trece | No hace falta |
| Dibujo o rótulo propio | parte1 a parte4, espejo, siete | No hace falta |
| JC a cámara | otrodia, cierre | No hace falta |
| Mixta | annette | **Sí**: Fairbanks y Eielson en los sesenta y setenta, Denali y paisaje. Es el caso 05 de esta prueba |
| Imagen de la serie | s1, empate, moneda, otro, hankins | Solo para localizar episodio y minuto. El archivo depende de un permiso, no de buscar mejor |

**Recomendación:** no gastar más búsqueda en las 13 escenas propias. Usar el buscador en `annette`, y para las cinco de la serie conseguir minuto exacto y permiso, o decidir ya su alternativa dibujada.

## ¿Hace falta una habilidad nueva?

Todavía no lo sé; depende de los resultados. Lo que ya se ve: el guion, los tiempos, la Etapa A, los adaptadores, los derechos y la biblioteca existen. Falta unirlos, añadir audio y conservar el segmento elegido. Eso apunta a ampliar lo que hay, no a crear otra habilidad.

## Gasto

$0. Cero llamadas a modelos externos. 6 búsquedas web de la sesión.
