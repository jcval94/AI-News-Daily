# Del guion al medio · 26 casos (C-MEDIA-01)

Experimento aislado: parte de un guion y trata de terminar con archivos de video, audio e imagen que se puedan abrir, que correspondan a la frase y que se puedan usar.

**Estado: el motor está listo y probado sin red. La recuperación todavía no se ha ejecutado**, porque el entorno no tiene salida a los proveedores. Ver [REPORT.md](REPORT.md).

## Qué hay

| Ruta | Qué es |
|---|---|
| `input/` | Guion (`script.md`, `script.json` del contrato T13) y plan semántico con los momentos (`media_requests.json`) |
| `oracle/` | Respuesta esperada y restricciones. El buscador se niega a arrancar si las ve |
| `config.json`, `FREEZE.json` | Topes, umbrales y huellas de lo congelado |
| `s2m/` | Búsqueda, derechos, comprobación física, modelos locales, métricas |
| `generated/` | Ilustraciones y sonidos originales, con su generador. No cuentan como recuperados |
| `gallery/` | Galería con filtros y calificaciones |
| `tests/` | Pruebas sin red |

Los medios no se guardan en el repositorio: van en el ZIP.

## Reproducir

```bash
M=experiments.media_retrieval_stress.script_to_media_26
python -m unittest discover -s experiments/media_retrieval_stress/script_to_media_26/tests -t .

# Buscar y descargar. Necesita red, FFmpeg, torch y transformers. Hazlo en una copia sin la carpeta oracle.
python -m $M.s2m.run_case --scenes s01,s02,s06,s07,s15 --out /tmp/s2m

# Con la revisión escrita en review/decisions.json
python -m $M.s2m.build --cases /tmp/s2m
python -m $M.generated.make --out /tmp/originales
python -m $M.gallery.make --cases /tmp/s2m --generated /tmp/originales --out /tmp/galeria          # carpeta para el ZIP
python -m $M.gallery.make --cases /tmp/s2m --generated /tmp/originales --out /tmp/galeria1 --embed   # un solo archivo, para el teléfono
```

`run_case` guarda después de cada archivo y retoma lo que falte. No usa claves ni servicios de pago.
