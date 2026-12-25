# Del guion al medio · 26 casos (C-MEDIA-01)

Experimento aislado: parte de un guion y termina con archivos de video, audio e imagen que se abren, corresponden a la frase y tienen licencia. Resultado vigente, el de la segunda ronda: 78 archivos y 26 enlaces, sin sustitutos. Lee primero [REPORT.md](REPORT.md).

## Qué hay

| Ruta | Qué es |
|---|---|
| `input/` | Guion (`script.md`, `script.json` del contrato T13) y plan semántico con los momentos (`media_requests.json`) |
| `oracle/` | Respuesta esperada y restricciones. El buscador se niega a arrancar si las ve |
| `config.json`, `FREEZE.json` | Topes, umbrales, huellas de lo congelado y lista de cambios posteriores |
| `s2m/` | `search` y `adapters` buscan, `rights` decide licencias, `av` comprueba, `models` puntúa en local, `run_case` corre un caso, `finish` baja lo elegido a mano, `build` calcula métricas, `library` prueba T12 y T13. De la segunda ronda: `identity` busca el nombre completo, `moment` busca la frase dentro del video y `second` arma lo que se entrega |
| `review/` | Veredictos, relevancia de candidatos, elecciones manuales, colocación y primer espectador. `second_round.json` es lo que se entrega hoy |
| `results/` | Consultas, candidatos, descargas, manifiesto, derechos, evaluación, fallos y métricas de la primera ronda. `second_round.json` trae la segunda |
| `generated/` | Ilustraciones y sonidos originales, con su generador. No cuentan como recuperados |
| `gallery/` | Galería con filtros y calificaciones. El HTML armado va en el ZIP |
| `tests/` | Pruebas sin red |

**Los medios no están en esta rama.** Viven en `claude/script-to-media-26-data`, una rama aparte que no se integra. Al borrarla se pierden los archivos, no las fichas: con `results/media_manifest.json` se vuelven a bajar.

## Reproducir

```bash
M=experiments.media_retrieval_stress.script_to_media_26
python -m unittest discover -s experiments/media_retrieval_stress/script_to_media_26/tests -t .

# Con los casos ya recuperados
git clone --depth 1 -b claude/script-to-media-26-data https://github.com/jcval94/AI-News-Daily /tmp/datos
python -m $M.s2m.build --cases /tmp/datos/cases
python -m $M.s2m.second --cases /tmp/datos/cases
python -m $M.s2m.library --cases /tmp/datos/cases            # con --second, lo de la segunda ronda
python -m $M.generated.make --out /tmp/originales
python -m $M.gallery.make --cases /tmp/datos/cases --out /tmp/galeria --zip "/tmp/Del guion al medio.zip"
python -m $M.gallery.make --cases /tmp/datos/cases --out /tmp/telefono --embed   # un solo archivo, con copias reducidas

# Buscar desde cero. Necesita red, FFmpeg, torch y transformers. Hazlo en una copia sin la carpeta oracle.
python -m $M.s2m.run_case --scenes s01,s02 --out /tmp/s2m
python -m $M.s2m.finish --scenes s01,s02 --out /tmp/s2m      # baja lo de review/manual.json
python -m $M.s2m.identity --scenes s02,s09 --out /tmp/s2m    # segunda ronda, sobre casos ya buscados
```

`run_case` guarda después de cada archivo y retoma lo que falte. No usa claves ni servicios de pago. Una búsqueda nueva puede traer otros resultados: los proveedores cambian.

La búsqueda con red corrió en GitHub Actions, con el workflow de la rama `claude/ci-script-to-media-26`.
