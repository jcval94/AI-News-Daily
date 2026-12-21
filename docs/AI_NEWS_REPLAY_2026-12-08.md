# AI News: replay local del 8 de diciembre de 2026

La [corrida 48202888077](https://github.com/jcval94/AI-News-Daily/actions/runs/48202888077) tuvo cobertura de noticias de 4/4 días y llegó a generar dos intentos. Se detuvo antes del juez editorial y no produjo kit. La demora del scheduler y este fallo de guion son problemas distintos; este replay no determina la causa de la demora.

## Resultado comprobado el 10 de diciembre

| Caso | Validador de producción | Inspección directa de la narración |
| --- | --- | --- |
| Intento 1 archivado | Rechaza: 5 de 6 bloques centrales | No aplica |
| Intento 2 archivado | Rechaza: índice declarado 4; el plan permite 5 | El ejemplo empieza en el bloque incorrecto |
| Mutación que solo cambia el índice | Acepta | **Falla**: el párrafo histórico sigue donde estaba |
| Control que también mueve el bloque hablado | Acepta | Pasa: el ejemplo abre el giro definido en el plan |

No fijar «bloque cinco» en reparaciones futuras: los índices son sobre `[opening, *beats, synthesis]` y el turno se resuelve desde el plan de cada episodio. Hoy el blob del validador en main coincide con el de la corrida. El control positivo usa texto archivado y prueba estructura, no calidad editorial; no es un guion candidato.

## Reproducir sin modelo ni otras llamadas de producción

Descarga el [ZIP diagnóstico](https://github.com/jcval94/AI-News-Daily/actions/runs/48202888077/artifacts/16237108289) si tienes acceso, coteja SHA-256 `4febd454902122725a4d35f722b4126dbde177f097d4b72dda0f1e6ef92d7a8f` y extrae en una carpeta temporal. Pon ahí una copia exacta de `pipeline/script_sections.py` del commit `07286d6ba0ed0c11fdde958def4611ad707f0b1a`. Guarda y ejecuta este verificador local al lado; requiere Python 3.10+ y solo lee los artefactos descargados. Las huellas de texto prueban este caso, no son reglas universales.

```python
from pathlib import Path
from copy import deepcopy
import json
from script_sections import SectionAlignmentError, expected_section_keys, materialize_writer_draft, parse_sectioned_script
directory = Path('scripts/2026-12-08')
plan = json.loads((directory/'episode_plan.json').read_text())
attempts = json.loads((directory/'writer_attempts.json').read_text())['attempts']
layout = expected_section_keys(plan)
target, = [i for i,b in enumerate(plan['beats'],1) if b['kind']=='turn']
for entry in attempts:
    try:
        materialize_writer_draft(entry['writer_draft'], plan)
    except SectionAlignmentError as e:
        assert str(e)==entry['validation_error'], str(e)
        print(f"ARCHIVED {entry['attempt']}: reproduced:", e)
    else:
        raise AssertionError('Archived rejection not reproduced')
draft = deepcopy(attempts[1]['writer_draft'])
wrong = draft['primary_memory_section_index']
assert wrong != target and 'Apollo 13' in draft['beats'][wrong-1]
# Swap only these two spoken blocks; this is a structural test, not a publishable edit.
fixed = deepcopy(draft)
fixed['primary_memory_section_index'] = target
fixed['beats'][wrong-1], fixed['beats'][target-1] = fixed['beats'][target-1], fixed['beats'][wrong-1]
metadata_only = deepcopy(draft)
metadata_only['primary_memory_section_index'] = target
def check_text(item):
    return 'En Apollo 13, el tanque' not in item['beats'][wrong-1] and 'Apollo 13' in item['beats'][target-1].split('\n\n',1)[0]
for name,item,valid in [('metadata-only',metadata_only,False),('moved spoken block',fixed,True)]:
    result=materialize_writer_draft(item,plan)
    parse_sectioned_script(result,plan)
    assert check_text(item)==valid
    print(f"{name}: structural gate passes; direct prose check {'passes' if valid else 'fails'}")
assert len(layout)==8 and layout[target]=='beat:beat_5_narrative_turn_apollo_m'
print("8 sections incl. opening/synthesis; turn resolved from plan; no model or editorial judge.")
```

## Siguiente comprobación

En la corrida regular siguiente, anotar hora real, cobertura, intento(s), aceptación de estructura, ejemplo dentro del bloque asignado según el plan, resultado editorial y evidencia del kit si existe. No confundir marcador colocado con prosa correcta. Si llega el kit, verificar imágenes/clips pertinentes y variados, procedencia, posibilidades de edición y cobertura de escenas. No recuperar el martes ni abrir otra corrida desde este diagnóstico. No se cambió el pipeline, no se invocaron modelos y no se publicó nada.
