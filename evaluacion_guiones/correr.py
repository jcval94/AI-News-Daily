"""Corre la parte de OpenAI de las rondas de guiones: cada prueba con los modelos, variantes y nivel de razonamiento
que diga pruebas.json (ronda guiones-1: nano con y sin skill y mini; guiones-3: modelos GPT-6 con la skill).

    python evaluacion_guiones/correr.py                 # lo que corre el workflow ronda-guiones.yml
    python evaluacion_guiones/correr.py --en-seco       # arma los pedidos y estima el costo, sin llamar a la API

Solo corre si existe evaluacion_guiones/AUTORIZO.json con el tope en USD que aprobó José Carlos, y se detiene antes de
la llamada que podría pasarlo. Usa OPENAI_API_KEY y OPENAI_MODEL (por defecto el del pipeline, gpt-5.4-nano) y los
precios de config/cost_rates.json. Escribe evaluacion_guiones/salidas/*.json y resumen.json. Sin dependencias.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SALIDAS = AQUI / "salidas"
MAX_SALIDA = 6000                 # tokens de salida por llamada (incluye razonamiento); pruebas.json puede cambiarlo


def _guion():
    spec = importlib.util.spec_from_file_location("guion_skill", RAIZ / ".claude/skills/guion/scripts/guion.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _tarifas(modelo: str) -> dict:
    tarifas = json.loads((RAIZ / "config/cost_rates.json").read_text(encoding="utf-8"))["models"]
    extra = AQUI / "tarifas_extra.json"          # precios de modelos que el pipeline no usa, solo para esta ronda
    if extra.exists():
        tarifas = {**json.loads(extra.read_text(encoding="utf-8"))["models"], **tarifas}
    if modelo in tarifas:
        return tarifas[modelo]
    raise SystemExit(f"No hay precio para {modelo} en config/cost_rates.json; no corro sin poder topar el gasto.")


def _tokens(texto: str) -> int:
    return len(texto) // 3 + 1    # estimación conservadora para español


def _llamar(clave: str, modelo: str, pedido: dict, esfuerzo: str | None = None) -> dict:
    cuerpo = {"model": modelo, "max_completion_tokens": MAX_SALIDA,
              "messages": [{"role": "system", "content": pedido["sistema"]},
                           {"role": "user", "content": pedido["usuario"]}]}
    if esfuerzo:
        cuerpo["reasoning_effort"] = esfuerzo
    cuerpo = json.dumps(cuerpo).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=cuerpo, method="POST",
                                 headers={"Authorization": f"Bearer {clave}", "Content-Type": "application/json"})
    for intento in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and intento < 2:
                time.sleep(5 * (intento + 1))
                continue
            raise SystemExit(f"OpenAI respondió {e.code}: {e.read()[:300]!r}")
    raise SystemExit("OpenAI no respondió")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--en-seco", action="store_true")
    p.add_argument("--pruebas", type=Path, default=AQUI / "pruebas.json")
    a = p.parse_args(argv)
    global MAX_SALIDA, SALIDAS
    G = _guion()
    pruebas = json.loads(a.pruebas.read_text(encoding="utf-8"))
    MAX_SALIDA = int(pruebas.get("max_salida", MAX_SALIDA))
    if pruebas.get("ronda", "guiones-1") != "guiones-1":     # la primera ronda vive en salidas/ tal cual
        SALIDAS = SALIDAS / pruebas["ronda"]
    base = os.environ.get("OPENAI_MODEL") or "gpt-5.4-nano"
    modelos = pruebas.get("modelos") or [{"modelo": base, "etiqueta": "openai", "variantes": ["con-skill", "sin-skill"]}]
    pedidos = []                                  # (prueba, variante, pedido, modelo, tarifa, esfuerzo)
    for m in modelos:
        modelo = base if m["modelo"] == "${OPENAI_MODEL}" else m["modelo"]
        tarifa = _tarifas(modelo)
        for pr in pruebas["pruebas"]:
            texto = (AQUI / pr["material"]).read_text(encoding="utf-8")
            for v in m["variantes"]:
                pedidos.append((pr["id"], f"{m['etiqueta']}-{v}",
                                G.prompt(texto, pr["tarea"], v == "con-skill", pr["instruccion"]), modelo, tarifa,
                                m.get("esfuerzo")))
    peor = lambda pd, tarifa: (_tokens(pd["sistema"] + pd["usuario"]) * tarifa["input_per_million"]
                               + MAX_SALIDA * tarifa["output_per_million"]) / 1e6
    print(f"{len(pedidos)} llamadas; costo máximo posible ≈ {sum(peor(x[2], x[4]) for x in pedidos):.3f} USD")
    if a.en_seco:
        return 0
    autorizo = AQUI / "AUTORIZO.json"
    if not autorizo.exists():
        print("Sin AUTORIZO.json: no llamo a la API.")
        return 0
    tope = float(json.loads(autorizo.read_text(encoding="utf-8"))["tope_usd"])
    clave = os.environ.get("OPENAI_API_KEY")
    if not clave:
        raise SystemExit("Falta OPENAI_API_KEY")
    SALIDAS.mkdir(parents=True, exist_ok=True)
    gastado, hechas = 0.0, []
    for pid, variante, pedido, modelo, tarifa, esfuerzo in pedidos:
        destino = SALIDAS / f"{pid}__{variante}.json"
        if destino.exists():
            previo = json.loads(destino.read_text(encoding="utf-8"))
            gastado += previo["costo_usd"]
            hechas.append(previo)
            continue
        if gastado + peor(pedido, tarifa) > tope:
            print(f"Me detengo antes de {pid} {variante}: podría pasar el tope de {tope} USD (gastado {gastado:.4f}).")
            break
        r = _llamar(clave, modelo, pedido, esfuerzo)
        uso = r.get("usage", {})
        costo = (uso.get("prompt_tokens", 0) * tarifa["input_per_million"]
                 + uso.get("completion_tokens", 0) * tarifa["output_per_million"]) / 1e6
        gastado += costo
        salida = {"prueba": pid, "variante": variante, "modelo": r.get("model", modelo), "esfuerzo": esfuerzo,
                  "texto": r["choices"][0]["message"]["content"], "uso": uso, "costo_usd": round(costo, 6)}
        destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        hechas.append(salida)
        print(f"{pid} {variante}: {uso.get('completion_tokens')} tokens de salida, {costo:.4f} USD")
    resumen = {"ronda": pruebas.get("ronda"), "modelos": sorted({h["modelo"] for h in hechas}), "llamadas": len(hechas),
               "costo_usd": round(gastado, 6), "tope_usd": tope}
    (SALIDAS / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
