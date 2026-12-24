# El archivo guion.md

Un guion es un Markdown normal que se lee de corrido y que `.claude/skills/guion/scripts/guion.py` entiende. Empieza con
`python .claude/skills/guion/scripts/guion.py plantilla --formato video > guion.md`.

```markdown
---
episodio: luz-verde            # se vuelve el episode_id del contrato
revision: 1                    # súbelo cada vez que cambie la locución
idioma: es-MX
formato: video                 # video | datos | suelto | short | intro («ensayo» se lee como video)
duracion_objetivo: 10          # minutos (solo para avisar)
velocidad: 2.5                 # palabras por segundo al hablar (≈150 por minuto); mídela con su voz
titulo: Las pruebas pasaron. La pregunta no.   # menos de 60 caracteres
miniatura: Palomita verde enorme y Lucía mirándola de reojo | ¿QUIÉN REVISÓ?   # qué se ve | 1 a 4 palabras
pregunta: ¿Quién comprueba lo que una máquina da por terminado?
tesis: La idea central (opcional; importar la trae de episode_plan.json); no se dice en voz alta
pregunta_final: La única pregunta que puede quedar al final (opcional)
promesa: Lo que el video sí puede mostrar
---

## [apertura] Título de trabajo
> visual: Qué ve el público (obligatorio para editar)
> abre: p1                     # promesa que se abre; se paga con «> paga: p1»
> motivo: luz verde            # imagen o frase que regresa 2 a 4 veces
> gancho: Son las dos          # trozo literal que puede ir primero en la edición

Locución, tal cual se va a decir.

## [cifra] Lo que dice el registro
> visual: Gráfico de barras
> claims: c1                   # obligatorio en cifra, revelacion y cita
> valor: 7                     # el contador
> grafico: barras | Título     # tipo de gráfico; la tabla va debajo
| Semana | Revisados |
|---|---|
| 1 | 3 |

Locución…

## [cierre] Volver a la luz
> visual: La imagen del inicio
> paga: p1
> cta: Una sola acción, ligada a lo que se descubrió

Locución…

## Afirmaciones
- c1: Texto exacto de lo que se afirma | fuente: archivo o enlace | estado: verificado | limites: qué no prueba; otro límite
```

## Intenciones (las mismas del contrato T13 y de `recetas.combinaciones.intencion`)

| Intención | Para qué | Efecto que suele elegir el editor |
|---|---|---|
| `apertura` | gancho, apuesta y promesa | cold open, voz antes del clip, título |
| `seccion` | cambio de parte (`> titulo:`) | tarjetas + título de letras con raya |
| `cifra` | un dato (`> valor:`, tabla) | zoom 0.25 s antes y contador o gráfico |
| `explicacion` | desarrollo | explicador lateral, b-roll |
| `definicion` | nombrar un concepto ya explicado (`> termino:`, `> definicion:`) | tarjeta de definición |
| `revelacion` | lo que cambia la lectura (`> frase:`) | frase destacada |
| `cita` | palabras de otra persona (`> cita:`, `> autor:`) | cita con fondo desenfocado |
| `profundidad` | un momento íntimo o de peso | desenfoque y texto detrás de él |
| `cierre` | payoff, pregunta y CTA (`> frase:`) | fundido a negro, conclusión sola, pantalla final |

## Otras claves

- `> ancla:` trozo literal de la locución para alinear con la grabación (por defecto, las primeras 6 palabras).
- `> medio: evidencia | propósito` (también `contexto`, `grafico`, `decoracion`): un medio previsto; queda como cue.
- `> hipotetica: sí` obliga a anunciarla («imagina», «supongamos»).
- `> pausa: 1.5` segundos de silencio; cuentan en la duración, no en la voz.
- `> observar: 6` segundos de visual sin voz para mirar un resultado (un gráfico, una tabla). Cuentan en la
  duración y `revisar` los suma aparte: voz, visual sin voz y pausas.
- `> depende: c1, lectura` lo que tiene que haberse dicho antes: una afirmación (la primera escena que la cita), un
  `> id:` fijo o un capítulo del mapa. Si el orden lo rompe, `revisar` bloquea. Los ids s1, s2… no sirven aquí
  porque cambian al mover escenas: fija uno con `> id:`.
- `> capitulo: Q-ERAS` la escena es parte de ese capítulo del mapa (episodios de datos).
- `> id: e7` fija el id de la escena (por defecto s1, s2…). Cambiarlo rompe la alineación con versiones anteriores.

`abre`, `paga`, `motivo`, `cta`, `hipotetica`, `pausa`, `observar`, `depende` y `capitulo` sirven para revisar y no
viajan en el contrato (los tiempos estimados sí incluyen pausas y tiempo para mirar).

## Mapa de capítulos (episodios de datos)

Lo arma la skill `capitulos` de DataCollectionMov y viene al final de su `escaleta.md`. No se escribe a mano: si el
orden de la investigación cambia, se vuelve a armar. `guion.py mapa guion.md --mapa arquitectura.json` avisa si el
mapa pegado ya no coincide.

```markdown
## Mapa de capítulos
> fuente: bob-ross:arquitectura · capitulos 0.2.0
- Q-FOGATA: ¿Cuántas personas hay…? | resultado: R-FOGATA | estado: comprobado | signo: negativo | cifras: 1 | depende: — | editorial: — | observar: 8 | voz: 140 | pausa: 2
- Q-CREDITOS: ¿Sabe la tabla quién pintó…? | resultado: R-STE | estado: comprobado | signo: negativo | depende: Q-FOGATA | observar: 8 | voz: 140 | pausa: 2
```

`depende` = la bitácora registra (o muestra con cita) que ese resultado provocó esta pregunta: el orden es
obligatorio. `editorial` = un puente que nadie registró: se puede mover, con aviso. Dos capítulos sin camino entre
ellos son independientes y se pueden intercambiar. Un capítulo `pendiente` no se cuenta como hallazgo; uno `nulo` o
`negativo` se paga como cualquier resultado.
