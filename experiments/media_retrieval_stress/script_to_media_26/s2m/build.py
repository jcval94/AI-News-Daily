"""Une los resultados por caso con la revisión y escribe manifiesto, métricas, derechos, fallos y evaluación.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.build --cases CARPETA_DE_CASOS --out results
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
MODALITIES = ("image", "video", "audio")
TARGET = {"image": 2, "video": 2, "audio": 1}


def read(path, default=None):
    path = Path(path)
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def rate(n, d):
    return {"n": n, "of": d, "rate": round(n / d, 3) if d else None}


def hold(asset: dict, review: dict | None) -> str | None:
    """Motivo para no usar un archivo aunque su licencia sea abierta."""
    if (review or {}).get("rights_hold"):
        return review["rights_hold"]
    if asset["rights"]["status"] == "eligible" and asset["rights"].get("attribution") and not (asset.get("creator") or "").strip():
        return "La licencia pide dar crédito y la ficha no dice quién es el autor."
    return None


def small(asset: dict) -> bool:
    """La biblioteca de producción (T12) pide 720 px en el lado corto."""
    t = asset.get("technical") or {}
    return asset["modality"] != "audio" and min(t.get("width") or 0, t.get("height") or 0) < 720


def status(asset: dict, review: dict | None) -> str:
    """Un resumen legible. Los tres ejes se guardan aparte y nunca se pierden."""
    if review and review["verdict"] == "reject":
        return "REJECTED"
    if asset["state"] != "TECHNICALLY_VALID":
        return asset["state"]
    if not review:
        return "TECHNICALLY_VALID"
    if asset["rights"]["status"] != "eligible" or hold(asset, review):
        return "RIGHTS_PENDING"
    return "READY_FOR_LOCAL_EDIT"


def assign(scene: dict, assets: list[dict]) -> list[dict]:
    """Cada archivo va a un momento de su modalidad: lo exacto a lo exacto, lo contextual a lo contextual."""
    needs = [{"scene_id": scene["scene_id"], "moment_id": m["moment_id"], "phrase": m["phrase"], "enter_s": m["enter_s"], "duration_s": m["duration_s"],
              "modality": x, "need_kind": m["need_kind"], "alternative": m["editorial_alternative"], "asset_id": None, "coverage": "none"} for m in scene["moments"] for x in m["modalities"]]
    left = list(assets)
    for wanted in ("exact", "contextual"):
        for same in (True, False):
            for n in needs:
                if n["asset_id"] or (n["need_kind"] == wanted) != same:
                    continue
                hit = next((a for a in left if a["modality"] == n["modality"] and a["verdict"] == wanted), None)
                if hit:
                    left.remove(hit)
                    n.update(asset_id=hit["asset_id"], coverage=wanted)
    return needs


def place(scene: dict, assets: list[dict], chosen: list[dict]) -> tuple[list[dict], list[dict]]:
    """Aplica el emparejamiento editorial de review/placements.json. Devuelve los huecos del plan y todo lo colocado.

    Un recurso puede ir a un momento que no lo pedía; entonces cuenta como recurso del caso, pero no cubre ese hueco.
    """
    needs, by_id, placed = assign(scene, []), {a["asset_id"]: a for a in assets}, []
    count = Counter()
    for c in chosen:
        a = by_id.get(c["asset_id"])
        if not a or not a.get("file") or a["verdict"] not in ("exact", "contextual") or hold(a, a.get("review")):
            raise ValueError(f"{c['asset_id']} no se puede colocar: falta el archivo, la revisión lo rechazó o hay duda de derechos")
        count[a["modality"]] += 1
        if count[a["modality"]] > TARGET[a["modality"]]:
            raise ValueError(f"{scene['scene_id']} pasa del objetivo de {a['modality']}")
        moment = scene["moments"][c["moment"] - 1]
        coverage = c.get("coverage") or a["verdict"]
        placed.append({"scene_id": scene["scene_id"], "asset_id": a["asset_id"], "modality": a["modality"], "moment_id": moment["moment_id"], "phrase": moment["phrase"], "enter_s": moment["enter_s"], "coverage": coverage})
        slot = next((n for n in needs if n["moment_id"] == moment["moment_id"] and n["modality"] == a["modality"] and not n["asset_id"]), None)
        if slot:
            slot.update(asset_id=a["asset_id"], coverage=coverage)
    return needs, placed


def build(cases_dir: Path, lab: Path = HERE) -> dict:
    scenes = read(lab / "input/media_requests.json")["scenes"]
    decisions = read(lab / "review/decisions.json", {"assets": {}})["assets"]
    relevance = read(lab / "review/relevance.json", {"candidates": {}})["candidates"]
    generated = read(lab / "generated/manifest.json", {"assets": []})["assets"]
    editorial = read(lab / "review/placements.json", {"scenes": {}})["scenes"]
    queries, candidates, acquisition, assets, needs, failures, per_case, placed, machine = [], [], [], [], [], [], [], [], []
    pending = []
    for scene in scenes:
        sid = scene["scene_id"]
        case = read(cases_dir / sid / "case.json")
        own = [g for g in generated if g["scene_id"] == sid]
        if not case:
            pending.append(sid)
            needs += assign(scene, [])
            per_case.append({"scene_id": sid, "searched": False, "generated": len(own)})
            continue
        queries += case["queries"]
        for rows in case["candidates"].values():
            candidates += [{k: c.get(k) for k in ("scene_id", "strategy", "modality", "rank", "provider", "searched_with", "query", "candidate_id", "title", "creator", "date", "source_url",
                                                  "width", "height", "duration_s", "identity_in_text", "lexical_score", "rights")} for c in rows]
        acquisition += [{"scene_id": sid, **a} for a in case["acquisition"]]
        chosen = {i: s for s in "MED" for k, v in case["picks"].items() if k[0] == s for i in v}      # si la máquina ya lo aceptó, es suyo aunque yo lo volviera a elegir
        mine = []
        for a in case["assets"]:
            review = decisions.get(a["asset_id"])
            row = {**a, "folder": f"cases/{sid}", "round": 2 if a["found_by"] == "F" else 1, "selected_by": chosen.get(a["asset_id"]), "review": review, "verdict": (review or {}).get("verdict"), "status": status(a, review),
                   "axes": {"physical": a["state"], "semantic": (review or {}).get("verdict", "sin revisar"), "rights": "review_required" if hold(a, review) else a["rights"]["status"]}}
            assets.append(row)
            if row["selected_by"] in ("D", "E") and a["origin"] == "automatic" and row["verdict"] in ("exact", "contextual") and a.get("file") and not hold(a, review):
                mine.append(row)
        alone = assign(scene, mine)            # solo la máquina: la revisión únicamente descarta
        machine += alone
        if sid in editorial:
            filled, here = place(scene, [a for a in assets if a["scene_id"] == sid], editorial[sid])
        else:
            filled, here = alone, [{k: n[k] for k in ("scene_id", "asset_id", "modality", "moment_id", "phrase", "enter_s", "coverage")} for n in alone if n["asset_id"]]
        placed += here
        needs += filled
        for n in filled:
            if n["asset_id"]:
                continue
            pool = [c for k, rows in case["candidates"].items() if k[0] in "BC" and k.endswith(n["modality"]) for c in rows]
            named = [c for c in pool if c["identity_in_text"]]
            tried = [a for a in case["assets"] if a["modality"] == n["modality"]]
            reason = ("sin_candidatos" if not pool else "ninguno_nombra_la_identidad" if not named else
                      "sin_derechos_claros" if not any(c["rights"]["status"] == "eligible" for c in named) else
                      "descarga_o_decodificacion" if tried and not any(a["state"] == "TECHNICALLY_VALID" for a in tried) else "no_paso_la_verificacion")
            failures.append({**{k: n[k] for k in ("scene_id", "moment_id", "phrase", "modality", "alternative")}, "reason": reason, "candidates": len(pool), "named": len(named)})
        first = [a for a in case["assets"] if a["found_by"] != "F"]
        per_case.append({"scene_id": sid, "searched": True, "generated": len(own), **{m: Counter(x["coverage"] for x in here if x["modality"] == m) for m in MODALITIES},
                         "seconds": round(sum(a.get("seconds") or 0 for a in first) + sum(q["seconds"] for q in case["queries"]), 1), "cost": case.get("cost", {})})
    metrics = measure(queries, candidates, [a for a in assets if a["round"] == 1], needs,      # la segunda ronda se cuenta en second.py
                       per_case, relevance, placed, machine, cases_dir)
    metrics["pending_scenes"] = pending
    metrics["generated_locally"] = Counter(g["modality"] for g in generated)
    return {"queries": queries, "candidates": candidates, "acquisition": acquisition, "assets": assets, "needs": needs, "placements": placed, "failures": failures, "metrics": metrics, "generated": generated}


def measure(queries, candidates, assets, needs, per_case, relevance, placed, machine, cases_dir):
    by_id = {a["asset_id"]: a for a in assets}
    searched = [p["scene_id"] for p in per_case if p["searched"]]
    out = {"schema_version": 1, "scenes_searched": len(searched), "scenes_total": len(per_case)}
    table = {}
    for m in MODALITIES:
        rows = [a for a in assets if a["modality"] == m]
        used = [by_id[n["asset_id"]] for n in placed if n["modality"] == m]
        level = Counter(n["coverage"] for n in placed if n["modality"] == m)
        alone = [n for n in machine if n["modality"] == m and n["asset_id"]]
        table[m] = {"target": TARGET[m] * 26, "found": len({c["candidate_id"] for c in candidates if c["modality"] == m and c["identity_in_text"]}),
                    "downloaded": sum(a.get("sha256") is not None and not a.get("derived_from") for a in rows), "valid": sum(a["state"] == "TECHNICALLY_VALID" and not a.get("derived_from") for a in rows),
                    "delivered": len(used), "exact": level["exact"], "contextual": level["contextual"],
                    "usable": sum(a["status"] == "READY_FOR_LOCAL_EDIT" for a in used), "editable": sum(a["status"] == "READY_FOR_LOCAL_EDIT" and not small(a) for a in used),
                    "scenes_with_useful": rate(len({a["scene_id"] for a in used}), len(searched)), "scenes_with_exact": rate(len({n["scene_id"] for n in placed if n["modality"] == m and n["coverage"] == "exact"}), len(searched)),
                    "machine_alone": {"delivered": len(alone), "exact": sum(n["coverage"] == "exact" for n in alone), "scenes_with_useful": rate(len({n["scene_id"] for n in alone}), len(searched))},
                    "delivered_by_origin": Counter("derived" if a.get("derived_from") else "machine" if a["origin"] == "automatic" and a["selected_by"] in ("D", "E") else "hand" for a in used)}
    out["by_modality"] = table
    strategies = {}
    for s in "ABC":
        strategies[s] = {}
        for m in MODALITIES:
            groups = defaultdict(list)
            for c in candidates:
                if c["strategy"] == s and c["modality"] == m:
                    groups[c["scene_id"]].append(c)
            top5 = [c for rows in groups.values() for c in sorted(rows, key=lambda c: c["rank"])[:5]]
            judged = [c for c in top5 if f"{c['scene_id']}|{c['candidate_id']}" in relevance]
            good = [c for c in judged if relevance[f"{c['scene_id']}|{c['candidate_id']}"] == 1]
            first = [c for c in judged if c["rank"] == 1]
            q = [x for x in queries if x["strategy"] == s and x["modality"] == m]
            picks = [by_id[i] for sid in searched for i in read(cases_dir / sid / "case.json")["picks"].get(f"{s}:{m}", []) if i in by_id]
            strategies[s][m] = {"calls": len(q), "errors": sum(x["status"] == "error" for x in q), "scenes_with_results": rate(len(groups), len(searched)), "precision_at_5": rate(len(good), len(judged)),
                                "top1_correct": rate(sum(c in good for c in first), len(first)), "physical_recovery": rate(sum(a["state"] == "TECHNICALLY_VALID" for a in picks), TARGET[m] * len(searched)),
                                "exact_files": rate(sum(a["verdict"] == "exact" for a in picks), len(picks)), "rejected_files": rate(sum(a["verdict"] == "reject" for a in picks), len(picks)),
                                "seconds": round(sum(x["seconds"] for x in q), 1)}
    for s in "DE":
        strategies[s] = {}
        for m in MODALITIES:
            picks = [a for a in assets if a["selected_by"] == s and a["modality"] == m]
            reviewed = [a for a in picks if a["verdict"]]
            strategies[s][m] = {"accepted": len(picks), "exact_files": rate(sum(a["verdict"] == "exact" for a in reviewed), len(reviewed)),
                                "useful_files": rate(sum(a["verdict"] != "reject" for a in reviewed), len(reviewed)), "false_positives": rate(sum(a["verdict"] == "reject" for a in reviewed), len(reviewed))}
    out["by_strategy"] = strategies
    providers = {}
    for name in sorted({a["provider"] for a in assets} | {q["provider"] for q in queries}):
        rows, calls = [a for a in assets if a["provider"] == name], [q for q in queries if q["provider"] == name]
        reviewed = [a for a in rows if a["verdict"]]
        providers[name] = {"calls": len(calls), "errors": sum(q["status"] == "error" for q in calls), "empty": sum(q["status"] == "empty" for q in calls), "files": len(rows),
                           "valid": sum(a["state"] == "TECHNICALLY_VALID" for a in rows), "useful": rate(sum(a["verdict"] in ("exact", "contextual") for a in reviewed), len(reviewed))}
    out["by_provider"] = providers
    spoken = sum(n["duration_s"] for n in needs)
    cover = lambda kind: rate(round(sum(n["duration_s"] for n in needs if n["coverage"] == kind), 1), round(spoken, 1))
    out["coverage"] = {"needs_exact": rate(sum(n["coverage"] == "exact" for n in needs), len(needs)), "needs_contextual": rate(sum(n["coverage"] == "contextual" for n in needs), len(needs)),
                       "seconds_exact": cover("exact"), "seconds_contextual": cover("contextual")}
    delivered = [by_id[n["asset_id"]] for n in placed]
    total = max(1, len(delivered))
    out["efficiency"] = {"useful_assets": len(delivered), "calls_per_useful": round(len(queries) / total, 2), "seconds_per_useful": round(sum(p.get("seconds", 0) for p in per_case) / total, 1),
                         "megabytes_per_useful": round(sum(a.get("bytes") or 0 for a in assets) / 1e6 / total, 1), "duplicates": sum(bool(a.get("duplicate")) for a in assets),
                         "files_added_by_hand": sum(a["origin"] == "manual" for a in assets), "machine_files_rescued_by_hand": sum(a.get("rescued_by") == "manual" for a in assets), "cost_usd": 0, "paid_ai_calls": 0}
    exact_auto = [a for a in assets if a["selected_by"] == "D" and a["verdict"]]
    strict = [a for a in exact_auto if a["verdict"] == "exact"]
    has = lambda m: {"machine_alone": table[m]["machine_alone"]["scenes_with_useful"], "after_hand": table[m]["scenes_with_useful"]}
    out["goals"] = {"identification": {"goal": .95, "got": None, "note": "Mide el plan contra el contrato; el mismo autor escribió ambos, así que no demuestra comprensión."},
                    "accepted_precision": {"goal": .9, "got": rate(sum(a["verdict"] != "reject" for a in exact_auto), len(exact_auto)), "exact_only": rate(len(strict), len(exact_auto))},
                    "video": {"goal": .7, "got": has("video")}, "audio": {"goal": .6, "got": has("audio")}, "image": {"goal": .85, "got": has("image")},
                    "contextual_passed_as_exact_by_the_machine": {"goal": 0, "got": sum(a["verdict"] == "contextual" for a in exact_auto), "of": len(exact_auto)}}
    out["per_case"] = per_case
    return out


def write(data: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, key in (("queries.jsonl", "queries"), ("candidates.jsonl", "candidates"), ("acquisition_log.jsonl", "acquisition")):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in data[key]), "utf-8")
    dump = lambda name, value: (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", "utf-8")
    dump("media_manifest.json", {"schema_version": 1, "assets": data["assets"], "generated_locally": data["generated"], "placements": data["placements"], "needs": data["needs"]})
    dump("failures.json", {"schema_version": 1, "failures": data["failures"]})
    dump("metrics.json", data["metrics"])
    with (out / "rights_report.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["recurso", "caso", "modalidad", "fuente", "autor", "licencia", "derechos", "motivo", "credito", "url", "sha256"])
        for a in data["assets"]:
            w.writerow([a["asset_id"], a["scene_id"], a["modality"], a["provider"], a.get("creator"), a["rights"]["license"], a["axes"]["rights"], hold(a, a.get("review")) or a["rights"]["reason"],
                        credit(a) if a["rights"].get("attribution") else "", a.get("source_url"), a.get("sha256")])
    with (out / "evaluation.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["recurso", "caso", "modalidad", "estrategia", "estado", "revision", "motivo", "base", "puntaje_automatico", "etiqueta_automatica"])
        for a in data["assets"]:
            s, r = a.get("semantic_auto") or {}, a.get("review") or {}
            w.writerow([a["asset_id"], a["scene_id"], a["modality"], a.get("selected_by") or a["found_by"], a["status"], r.get("verdict", ""), r.get("why", ""), r.get("basis", ""), s.get("score", ""),
                        s.get("label") or "; ".join(t[0] for t in (s.get("tags") or [])[:3])])


def credit(a: dict) -> str:
    return f"{a.get('title') or 'Sin título'} · {a.get('creator') or 'autor no indicado'} · {a['rights']['license']} · {a.get('source_url')}" + (" · recortado" if a.get("segment") else "")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--out", type=Path, default=HERE / "results")
    a = p.parse_args(argv)
    data = build(a.cases)
    write(data, a.out)
    print(json.dumps(data["metrics"]["by_modality"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
