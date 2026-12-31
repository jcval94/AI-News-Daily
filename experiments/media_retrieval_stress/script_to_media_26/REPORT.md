# Informe · C-MEDIA-01

25 de diciembre de 2026. De un guion de 26 escenas a archivos que se abren, corresponden a una frase y tienen licencia.

## Segunda ronda, la vigente

JC revisó la primera entrega. Le sirvió para temas generales y falló en los casos específicos: a falta de Khan Baba le di la plaza de su ciudad, y a falta del Mago del Tiempo, una ruleta de casino. Repetí las pruebas con otra regla: **aparece la cosa misma, como archivo o como enlace comprobado, o el hueco queda vacío**.

| | Lugares | Archivos | Exactos | Casi | Editables | Enlaces | Casos con archivo | Casos con archivo o enlace |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Videos | 52 | 22 | 19 | 3 | 14 | 21 | 15 de 26 | 25 de 26 |
| Audios | 26 | 13 | 12 | 1 | 13 | 2 | 13 de 26 | 14 de 26 |
| Imágenes | 52 | 43 | 37 | 6 | 33 | 3 | 22 de 26 | 24 de 26 |

- **Exacto** es lo que dice la frase. **Casi** es la misma cosa con un detalle distinto, y el detalle se dice: «Es la LX-300+, una versión posterior».
- Quité 39 de los 106 recursos de la primera ronda y entraron 11 nuevos. Quedan 78.
- De los 26 enlaces, 13 declaran licencia abierta, 10 piden permiso, 1 se compra y 2 tienen los derechos en duda. Los 26 existen. Solo pude ver 8; de los demás conozco la ficha, el autor y a veces la miniatura.
- Ningún audio ha sido escuchado.

### Los casos que fallaron

| Caso | Primera ronda | Ahora |
|---|---|---|
| Khan Baba | Una plaza y tractores ajenos | Su foto, con licencia. Dos videos suyos con licencia abierta y un reportaje con minutos |
| El mago del tiempo | Ruletas y un reloj | El episodio oficial, minuto 16:11: la ruleta girando. La carta |
| Air Neos | Torneos de otros juegos | El episodio oficial, 17:23 la fusión y 17:42 Air Neos de cuerpo entero. La carta |
| Mr Bean | Un Mini cualquiera | Él mismo al volante de su Mini verde limón, en 1080p, con licencia de la productora |
| Zima Blue | Albercas | Un fragmento de 41 segundos. Pide permiso |
| Concorde | Un clip de 2002 | Además, los últimos aterrizajes grabados ese día, con licencia abierta |
| E-Type, LX-300 | Ningún video | Un E-Type de 1966 en arranque frío y una LX-300 imprimiendo, con licencia abierta |

Siguen sin aparecer: el derrumbe del Santa Helena, video de Berlín esa noche con derechos claros, un ave lira con motosierra y un shampoo de romero.

### Por qué falló la primera vez

El primer informe decía de los personajes: «No es un problema de búsqueda: no hay licencia abierta». **Era falso.** Fallé yo, de cinco maneras:

1. **Junté todos los nombres en una consulta.** Commons exige que aparezcan todas las palabras: «Arbab Khizer Hayat Khan Baba Pakistani Hulk» da cero, y «Arbab Khizer Hayat» da su foto.
2. **Solo busqué en catálogos de licencia abierta.** No miré Wikidata, ni páginas oficiales, ni YouTube filtrado por Creative Commons, donde estaban los 13 enlaces libres.
3. **Partí la identidad en piezas.** Una ruleta no es el Mago del Tiempo.
4. **Mi regla de derechos bloqueó al dueño.** Trató igual una foto de un muñeco de cera que los episodios que publica la productora de Mr Bean.
5. **Elegí el tramo con la descripción del caso, no con la frase.** Del Santa Helena tomé la montaña antes de la erupción.

### Estrategia F: identidad completa

Un nombre por consulta, un filtro que exige la identidad entera, los archivos que Wikidata asocia a la persona o cosa, y la frase buscada dentro de cada video. No llena huecos con sustitutos.

- **El programa** encontró la foto de Khan Baba, los videos de Mr Bean, el módem de 56k en imagen y sonido, y un iPhone mejor. Los nombres, y quién es el dueño de Mr Bean, se los di yo.
- **Buscó la frase dentro del video.** Recorrió 4,312 fotogramas de siete videos con «Maneja un Mini de color verde limón» y dio con la escena en el segundo 6. Yo quité el arranque sobrante y elegí los cuadros fijos.
- **Los 26 enlaces los encontré yo**, con búsqueda web y el navegador. El programa solo comprobó que existen y quién los publica.
- **Algunas consultas siguen sin respuesta** porque el proveedor estaba saturado: 10 de 324 en la última pasada, en seis casos.

### Qué cambia en la recomendación

Para lo específico, el orden correcto es: Wikidata → el nombre a secas en Commons y Openverse → YouTube con filtro Creative Commons → la página oficial → pedir permiso o grabarlo. Para lo general, la primera ronda sigue valiendo.

El paso de YouTube hoy es a mano. Automatizarlo pide una clave gratuita de YouTube Data API, que solo JC puede crear. La clave sirve para encontrar, no para descargar: YouTube no permite bajar los videos, así que hay que pedir el archivo al autor aunque la licencia sea abierta.

---

# Primera ronda

Lo que sigue es el informe original. Sus números no cambiaron; sus conclusiones sobre personajes y casos específicos quedan corregidas arriba.

| Modalidad | Objetivo | Encontrados | Descargados | Válidos | Exactos | Editables |
|---|---:|---:|---:|---:|---:|---:|
| Videos | 52 | 301 | 104 | 103 | 15 | 21 |
| Audios | 26 | 190 | 108 | 107 | 8 | 24 |
| Imágenes | 52 | 850 | 211 | 208 | 33 | 36 |

- **Encontrados:** candidatos distintos cuya ficha nombra lo que pide la escena.
- **Válidos:** se decodificaron. No dice nada de si sirven.
- **Exactos** y **Editables** salen solo de los 106 recursos colocados en el guion: 32 videos, 24 audios y 50 imágenes. El resto son sustitutos con rótulo.
- **Editables:** licencia abierta con autor y, en imagen y video, 720 px o más en el lado corto. Es el criterio de la biblioteca de producción (T12), que decodificó los 82 visuales y dio el mismo número: 57.
- 2 de los 24 audios salen de un video ya contado. No son fuentes aparte.
- **Ningún audio ha sido escuchado.** Solo hay ficha, etiquetas automáticas, sonoridad y espectrograma.

## Qué logró la máquina sola

| | Solo la máquina | Después de mi segunda pasada | Meta |
|---|---:|---:|---:|
| Casos con video útil | 15 de 26 (58 %) | 21 de 26 (81 %) | 70 % |
| Casos con audio útil | 20 de 26 (77 %) | 24 de 26 (92 %) | 60 % |
| Casos con imagen útil | 24 de 26 (92 %) | 26 de 26 | 85 % |
| Recursos útiles | 90 de 130 | 106 de 130 | — |
| Aceptados que sirven (D) | 69 de 74 (93 %) | — | 90 % |
| Aceptados que son exactos (D) | 43 de 74 (58 %) | — | — |
| Aceptados como específicos sin serlo (D) | **31 de 74** | — | 0 |

La meta de video no se cumplió sin ayuda. La de cero falsos exactos tampoco: 26 eran contextuales y 5 no servían. La identificación no se puede medir aquí, porque el mismo modelo escribió el guion, el plan y las respuestas.

## Estrategias

| | Precisión en 5 · video | · audio | · imagen | Primero correcto · video | Archivos exactos |
|---|---:|---:|---:|---:|---:|
| A · Literal | 8 de 61 | 5 de 49 | 19 de 125 | 4 de 16 | 8 de 68 |
| B · Semántica | 20 de 36 | 6 de 70 | 51 de 121 | 12 de 14 | 28 de 59 |
| C · Especializada | 36 de 109 | 13 de 130 | 60 de 130 | 10 de 26 | 35 de 74 |
| D · Verificada (B y C) | — | — | — | — | 43 de 74 |
| E · Alternativa | — | — | — | — | 0 de 35; sirven 22 |

- **Resolver primero la identidad es lo que más cambia.** Con los mismos proveedores, A acertó 8 archivos y B 28.
- **Elegir proveedor suma cobertura.** C fue la única con resultados en los 26 casos y las tres modalidades. B fue más certera en video.
- **D es la mejor para producir**, pero su filtro no distingue «es del tema» de «es exactamente eso».
- **E funciona para sonido** (13 de 15) y falla en imagen (5 de 12).

Recall@5 no se calcula: no hay lista completa de lo que existe.

## Proveedores

| Conservar | Consultas | Archivos que sirven |
|---|---:|---|
| Wikimedia Commons | 491 | 146 de 214 |
| Openverse, incluye Freesound | 263 | 102 de 126 |
| Archivos de artículos de Wikipedia | 68 | 37 de 57 |
| radio aporee, grabaciones de campo | 27 | 8 de 8 |
| Colecciones institucionales de Internet Archive | 13 | 3 de 3 |
| NASA, solo clima, geología y espacio | 72 | 11 de 13 |

**Quitar de la búsqueda general:** Library of Congress (56 de 60 consultas vacías), PeerTube, y los videos y audios sueltos de Internet Archive. Sumaron 310 consultas y ningún archivo utilizable, casi siempre por derechos sin comprobar.

## Caso por caso

Exactos + contextuales.

| | Caso | Video | Audio | Imagen |
|---|---|---:|---:|---:|
| 01 | Air Neos | 0+1 | 0+1 | 0+2 |
| 02 | Khan Baba | 0+2 | 0+1 | 0+1 |
| 03 | Dicotiledónea | 2+0 | — | 2+0 |
| 04 | Mr Bean | — | 0+1 | 0+1 |
| 05 | Alaska | 1+1 | 1+0 | 1+1 |
| 06 | Kamchatka | 2+0 | 0+1 | 2+0 |
| 07 | Shampoo con romero | — | 0+1 | 0+2 |
| 08 | Auchan | 0+1 | 1+0 | 2+0 |
| 09 | El mago del tiempo | 0+1 | 0+1 | 0+2 |
| 10 | Yogurt de fresa | 0+2 | 0+1 | 2+0 |
| 11 | Zima Blue | 0+1 | 0+1 | 0+2 |
| 12 | Monte Santa Helena | 0+2 | 1+0 | 2+0 |
| 13 | Muro de Berlín | 0+1 | 0+1 | 0+2 |
| 14 | Concorde | 0+1 | — | 1+1 |
| 15 | Módem | 1+0 | 1+0 | 1+1 |
| 16 | Primer iPhone | — | 0+1 | 2+0 |
| 17 | Jaguar E-Type | — | 0+1 | 2+0 |
| 18 | Ave lira | 1+0 | 0+1 | 2+0 |
| 19 | Amorphophallus titanum | 1+0 | 0+1 | 2+0 |
| 20 | Lago Nyos | 0+1 | 0+1 | 2+0 |
| 21 | La Ciotat | 2+0 | 0+1 | 1+1 |
| 22 | Ajolote | 0+2 | 1+0 | 1+1 |
| 23 | Glaciar en Groenlandia | 2+0 | 1+0 | 2+0 |
| 24 | Eclipse de 1991 | 1+1 | 1+0 | 2+0 |
| 25 | Harwell Dekatron | 2+0 | 1+0 | 2+0 |
| 26 | Epson LX-300 | — | 0+1 | 2+0 |

De los 130 huecos del plan, 52 quedaron cubiertos con algo exacto y 41 con algo contextual. En segundos, 39 % y 35 % de lo que pedía imagen o sonido.

## Lo más sorprendente

1. **La erupción del Santa Helena se oye.** Un muchacho la grabó desde 140 millas; según él, es la única grabación que existe (s12).
2. **Un video casero del eclipse** con «JUL. 11 1991, PM 1:25» impreso en pantalla (s24).
3. **El último aterrizaje comercial del Concorde en Heathrow**, según su autor, con licencia abierta (s14).
4. **Un robot que limpia una alberca bajo el agua**, que es justo lo que Zima era al principio (s11).
5. **La conferencia de Schabowski** del 9 de noviembre de 1989, del Archivo Federal Alemán (s13).

## Los fallos que importan

1. **La máquina confunde el tema con la cosa.** Aceptó un desfile en la *Place de la Concorde* como el avión, el discurso de Reagan de 1987 como la caída del Muro y la erupción de julio como la de mayo.
2. **Personajes y obras: 0 exactos** en Air Neos, Mr Bean, El mago del tiempo y Zima Blue. ~~No es un problema de búsqueda: no hay licencia abierta.~~ Falso; ver la segunda ronda.
3. **Cinco casos sin ningún video** (Mr Bean, shampoo, iPhone, E-Type, Epson) y 20 de 52 lugares vacíos.
4. **Los sonidos muy específicos no aparecieron:** ave lira con motosierra, LX-300, ni un módem cuya ficha confirme 56k.
5. **Una licencia que se contradice.** El Concorde en Helsinki dice CC BY 3.0 en su ficha y «All rights reserved» en la imagen. Solo se ve mirándolo. Lo retiré junto con otros dos archivos sin autor.

Fallos míos, ya corregidos: un choque de nombres pisó 10 archivos (repuestos y comprobados: 228 de 228 coinciden con su ficha), los `.ogv` sin fps se rechazaban, y Commons contestaba «ocupado» y el código lo leía como «sin resultados».

## Como primer espectador

De los 82 visuales, 55 se entienden solos y 27 necesitan rótulo. Es mi juicio y no es ciego: yo conocía los casos. El que cuenta es el de JC en la galería. Dos ejemplos: el bosque derribado parece palillos si nadie da la escala, y el yogurt casero sale blanco cuando la frase dice rosa.

## Contratos T12 y T13

Corren sin cambios (`results/library.json`). T12 aprueba 57 y manda 25 a revisión, casi todos por resolución. T13 arma un paquete válido con **0 recursos listos**, porque nadie ha dado permiso y no lo inventé. El contrato T13 contempla audio, pero la biblioteca T12 que lo alimenta solo lee imagen y video.

## Hallazgos para producción

No toqué producción. Son tareas posteriores, por orden de provecho:

1. **Openverse queda fuera por una etiqueta.** Entrega `by 2.0` y el filtro espera `CC BY 2.0`, así que rechaza todo lo CC BY y CC BY-SA (`media_acquisition.py:106`). Ejecutado. Aquí dio 102 archivos útiles.
2. **«Ocupado» se lee como vacío.** Commons devuelve un error con código 200. Puede explicar parte de los fallos de #137.
3. **No hay búsqueda de audio.** Los adaptadores de este laboratorio sirven de base.
4. **`archive_media` elige el MP4 más pequeño**, bueno para inspeccionar y malo para editar.
5. **Las licencias con enlace traducido o versión nacional se pierden** (`deed.es`, `3.0 de`, `3.0 nl`).
6. **`inspect_video` decodifica medio segundo.** T06 sí lo hace completo.

## Bob Ross, FEC01 revisión 2, solo planificación

Clasifiqué las 19 escenas del mapa de #117.

| Necesidad | Escenas | Qué hacer |
|---|---|---|
| Datos propios | tabla, faro, mapa, regla, trece | Nada que buscar |
| Dibujo o rótulo | parte1 a parte4, espejo, siete | Nada que buscar |
| JC a cámara | otrodia, cierre | Nada que buscar |
| Mixta | annette | **Resuelta en parte con el caso 05** |
| Imagen de la serie | s1, empate, moneda, otro, hankins | Permiso y minuto exacto, o dibujo |

**Para `annette` ya hay material:** montañas nevadas de Talkeetna (`s05-v07`), la cordillera de Alaska desde el aire (`s05-v09`, en la rama de datos), el ejército en Alaska en una película fechada en 1972 (`s05-v10`, 400×300), la base Eielson desde el aire (`s05-i03`, 619×416) y viento en Petersburg, Alaska (`s05-a06`). La foto de la base es posterior a 1981 y las montañas son actuales: ninguna muestra los años de Ross, así que el rótulo debe decirlo.

**Recomendación:** usar el caso 05 en `annette` y no gastar más búsqueda en las otras 13 escenas propias. Para las 5 de la serie, buscar más no ayuda: hay que pedir el permiso o decidir ya el dibujo.

## ¿Hace falta una habilidad nueva?

**No todavía.** Todo existe menos el paso que los une. Conviene ampliar la Etapa B del laboratorio y que `planear-montaje` la llame.

| | |
|---|---|
| Cuándo se activa | Después del guion y sus tiempos, antes de `planear-montaje`, y solo en escenas que piden material ajeno |
| Qué recibe | `script.json` y, por momento: identidad, lugar, fecha, qué debe verse, qué no, y una alternativa |
| Qué produce | Archivo, segmento, licencia, autor, exacto o contextual, y los huecos con su motivo |
| Qué entrega a montaje | `placements` y `media_manifest.json`: frase, segundo de entrada, segmento y si lleva rótulo |
| Qué puede ser automático | Buscar, filtrar licencias, bajar, decodificar, recortar, descartar lo ajeno al tema |
| Qué decide una persona | Exacto o contextual, fecha y lugar, derechos dudosos, escuchar el audio, colocación final |
| Cómo bajar el uso de IA | La búsqueda y el filtro no usan ninguna. Mandar a un modelo solo la hoja de los 2 o 3 finalistas por hueco, no los 421 archivos que revisé aquí |
| Qué migrar después | Adaptadores de audio, regla de autor obligatorio, error de «ocupado», elección de segmento y la galería. Una tarea por PR |

Revisarlo si el flujo se repite en dos episodios más: ahí sí tendría sentido una habilidad propia.

## Gasto

$0. Cero llamadas a servicios de IA de pago y cero claves. Usé modelos abiertos en CPU (CLIP, CLAP, AST), unos 750 minutos de GitHub Actions en un repositorio público, 1,319 consultas a proveedores y 6 búsquedas web. El planteamiento, la revisión de 421 archivos y la colocación los hizo esta sesión de Claude; no tengo una cifra de su consumo.

Por recurso útil: 12 consultas, 132 segundos de búsqueda y descarga, y 53 MB.
