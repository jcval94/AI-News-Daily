# Protocolo · C-MEDIA-01

Congelado el 25 de diciembre de 2026, antes de la primera búsqueda. `FREEZE.json` guarda las huellas de guion, plan, respuestas y configuración.

## Pregunta

¿Puede el sistema leer un guion, entender qué hay que mostrar y conseguir archivos de video, audio e imagen que se puedan abrir, que correspondan a la frase y que se puedan usar?

Línea base: el benchmark #137 localizó 14 de 15 referencias de imagen y 14 de 15 de video, y descargó 0 archivos.

## Qué recibe cada parte

| Archivo | Contenido | Lo lee el buscador |
|---|---|---|
| `input/script.md`, `input/script.json` | Guion sintético, contrato T13 1.0.0 | Sí |
| `input/media_requests.json` | Etapa A: identidad, momentos, consultas | Sí |
| `oracle/` | Respuesta esperada y restricciones | No. El workflow borra la carpeta antes de buscar y el programa se niega a empezar si la ve |

**Límite de la ceguera.** El guion, las respuestas y el plan los escribió el mismo modelo en la misma sesión. La separación impide que el buscador use las respuestas; no prueba que otro planificador llegue al mismo plan. El 26 de 26 de la Etapa A comprueba el contrato, no la comprensión.

## Estrategias

Mismo tope para A, B, C y E: 4 llamadas a proveedor por caso y modalidad, 12 resultados por llamada, 5 evaluados.

| | Consulta | Proveedores | Orden |
|---|---|---|---|
| A · Literal | La mención tal como está en el guion | Genéricos | El del proveedor, intercalado |
| B · Semántica | Identidad resuelta, en el idioma del archivo | Los mismos que A | Primero lo que nombra la identidad |
| C · Especializada | La misma identidad | Elegidos por caso, lugar, fecha y modalidad | Igual que B |
| D · Verificada | Sin búsquedas nuevas: une B y C | — | Descarga, mide y puntúa con modelos locales; elige segmento |
| E · Alternativa | Un sustituto declarado en el plan | Genéricos | Solo se usa cuando D no llena la necesidad, y siempre se rotula contextual |

D no es comparable en costo con A, B y C: descarga más. Se reporta su costo aparte.

Audio tiene 3 proveedores genéricos sin clave, no 4. Freesound y Xeno-canto piden clave propia; Freesound entra a través de Openverse.

## Verificación

- **Física.** Pillow decodifica la imagen; FFmpeg extrae entre 8 y 49 fotogramas por video y decodifica el clip y el audio exportados completos.
- **Semántica automática.** CLIP para imagen y video, CLAP y AST para sonido, contra los confundibles que declara el plan. Son modelos abiertos que corren en CPU. Umbral 0.5, fijado antes de ver resultados.
- **Semántica por revisión.** Claude mira cada imagen y cada hoja de fotogramas y decide exacto, contextual o rechazado contra `oracle/constraints.json`. En audio solo ve espectrograma, etiquetas y ficha: **no escucha**. Todo audio queda con escucha humana pendiente.
- **Derechos.** `pipeline/licenses.py` decide. Además: lo que alguien subió a Internet Archive fuera de colecciones institucionales queda pendiente, y una licencia abierta sobre la foto de un personaje protegido también.

## Estados

`state` (físico), `review` (semántico) y `rights` se guardan por separado. El estado resumido se deriva de los tres:

`NOT_FOUND` · `REFERENCE_ONLY` · `CANDIDATE` · `DOWNLOADED` · `TECHNICALLY_VALID` · `SEMANTICALLY_VERIFIED` · `RIGHTS_PENDING` · `READY_FOR_LOCAL_EDIT` · `REJECTED`

`READY_FOR_LOCAL_EDIT` pide las tres cosas y, si la licencia exige crédito, un autor. En la tabla del informe, «Editables» pide además 720 px en el lado corto, como T12. En este experimento significa que la licencia permite editar en local con su crédito; no es la aprobación editorial de JC.

## Métricas

- **Exacto**: cumple `exact_if`. **Contextual**: ayuda a la frase pero no es la cosa; debe llevar rótulo.
- **Precision@5 y Top-1**: sobre los 5 primeros candidatos de cada estrategia, juzgados por título, descripción y miniatura cuando existe.
- **Recall@5**: solo si hay conjunto de referencia. Aquí no lo hay, así que no se calcula.
- Cada proporción lleva su denominador.

Metas: identificación ≥ 95 %, precisión de aceptados ≥ 90 %, video ≥ 70 % de los casos, audio ≥ 60 %, imagen ≥ 85 %, cero contextuales presentados como exactos. No se cambian para alcanzarlas.

## Qué cuenta como intervención manual

Buscar, elegir o recortar algo fuera de `run_case`. Se registra con `origin: manual` y nunca suma al resultado automático.

## Gasto

Cero llamadas de pago. Cero claves. Los runners del laboratorio que llaman a OpenAI no se ejecutan.

## Segunda ronda

Agregada el 25 de diciembre de 2026, después de la revisión de JC. No reemplaza lo congelado: es otra prueba, con otra regla y sus propios números.

- **Regla:** aparece la cosa misma, como archivo o como enlace comprobado, o el hueco queda vacío. No hay sustitutos.
- **Exacto:** es lo que dice la frase. **Casi:** la misma cosa con un detalle distinto, que se escribe siempre. Son niveles por frase, no los `exact_if` de la primera ronda, así que los exactos de una y otra no se comparan directo.
- **Un nombre por consulta**, y la ficha debe traer la identidad completa.
- **Licencias:** una obra protegida solo pasa si la licencia la da su dueño.
- **Enlaces:** llevan dueño, licencia, cómo usarlo y si alguien los vio. Un minuto solo se anota después de verlo, o si es un capítulo que publica la propia página.
- **YouTube:** se consulta la ficha pública y se ve en el navegador. No se descarga nada.
- **Quién hizo qué:** los archivos los busca el programa; los enlaces los encontró esta sesión a mano.
