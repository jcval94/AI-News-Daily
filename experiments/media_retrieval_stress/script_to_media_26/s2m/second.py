"""Segunda ronda: la cosa misma, como archivo o como enlace comprobado, o el hueco vacío.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.second --cases CASOS --out results

Lee review/second_round.json. No toca los números de la primera ronda, que siguen en results/metrics.json.
Niveles: «exacto» es lo que dice la frase; «casi» es la cosa con un detalle distinto, y el detalle es obligatorio.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .build import HERE, MODALITIES, TARGET, build, hold, read, small

LEVELS, USES = ("exacto", "casi"), ("libre", "permiso", "compra", "duda")


def second(cases: Path, lab: Path = HERE, data: dict | None = None) -> dict:
    data = data or build(cases)
    spec = read(lab / "review/second_round.json")
    plans = {s["scene_id"]: s for s in read(lab / "input/media_requests.json")["scenes"]}
    by_id, first = {a["asset_id"]: a for a in data["assets"]}, {}
    for p in data["placements"]:
        first.setdefault(p["scene_id"], []).append(p["asset_id"])
    scenes = []
    for sid, plan in plans.items():
        mine, case = spec["scenes"][sid], read(cases / sid / "case.json")
        checked = {x["url"]: x for x in (case.get("identity_round") or {}).get("links", [])}
        machine = {i for k, v in case["picks"].items() if k[0] == "F" for i in v}
        files, count = [], dict.fromkeys(MODALITIES, 0)
        for f in mine.get("files", []):
            a = by_id[f["asset_id"]]
            if f["level"] not in LEVELS or (f["level"] == "casi" and not f.get("detail")):
                raise ValueError(f"{a['asset_id']}: nivel inválido o sin decir qué cambia")
            if not a.get("file") or a["state"] != "TECHNICALLY_VALID" or a["verdict"] == "reject" or a["rights"]["status"] != "eligible" or hold(a, a.get("review")):
                raise ValueError(f"{a['asset_id']} no se puede entregar: falta el archivo, se rechazó o hay duda de derechos")
            count[a["modality"]] += 1
            if count[a["modality"]] > TARGET[a["modality"]]:
                raise ValueError(f"{sid} pasa del objetivo de {a['modality']}")
            m = plan["moments"][f["moment"] - 1]
            files.append({**f, "modality": a["modality"], "phrase": m["phrase"], "enter_s": m["enter_s"], "new": a["asset_id"] not in first.get(sid, []), "found_by_name": a["asset_id"] in machine, "small": small(a)})
        links = []
        for n, x in enumerate(mine.get("links", []), 1):
            if x["level"] not in LEVELS or x["use"] not in USES or not x.get("owner") or not x.get("how") or "seen" not in x:
                raise ValueError(f"{sid}: a un enlace le falta nivel, dueño, uso o si se vio: {x['url']}")
            m, seen = plan["moments"][x["moment"] - 1], checked.get(x["url"]) or {}
            links.append({"id": f"{sid}-l{n}", **x, "phrase": m["phrase"], "enter_s": m["enter_s"], "exists": bool(seen.get("ok")) or x.get("exists_by") == "navegador", "title": x.get("title") or seen.get("title"), "publisher": seen.get("publisher")})
        covered = {(f["moment"], f["modality"]) for f in files} | {(x["moment"], x["modality"]) for x in links}
        empty = [{"moment": i, "phrase": m["phrase"], "modality": x} for i, m in enumerate(plan["moments"], 1) for x in dict.fromkeys(m["modalities"]) if (i, x) not in covered]
        kept = {f["asset_id"] for f in files}
        scenes.append({"scene_id": sid, "files": files, "links": links, "empty": empty, "advice": mine.get("advice"), "removed": [i for i in first.get(sid, []) if i not in kept]})
    table = {}
    for m in MODALITIES:
        fs, ls = [f for s in scenes for f in s["files"] if f["modality"] == m], [x for s in scenes for x in s["links"] if x["modality"] == m]
        has = lambda test: sum(test(s) for s in scenes)
        table[m] = {"target": TARGET[m] * len(scenes), "files": len(fs), "exact": sum(f["level"] == "exacto" for f in fs), "almost": sum(f["level"] == "casi" for f in fs), "new": sum(f["new"] for f in fs), "editable": sum(not f["small"] for f in fs),
                    "removed": sum(by_id[i]["modality"] == m for s in scenes for i in s["removed"]), "links": len(ls), "links_free": sum(x["use"] == "libre" for x in ls), "links_seen": sum(bool(x["seen"]) for x in ls),
                    "scenes_with_file": has(lambda s: any(f["modality"] == m for f in s["files"])), "scenes_with_exact_file": has(lambda s: any(f["modality"] == m and f["level"] == "exacto" for f in s["files"])),
                    "scenes_with_something": has(lambda s: any(f["modality"] == m for f in s["files"]) or any(x["modality"] == m for x in s["links"]))}
    nothing = [s["scene_id"] for s in scenes if not s["files"] and not s["links"]]
    return {"schema_version": 1, "rule": spec["rule"], "by_modality": table, "scenes_without_anything": nothing, "links_that_exist": sum(x["exists"] for s in scenes for x in s["links"]), "scenes": scenes}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--out", type=Path, default=HERE / "results")
    a = p.parse_args(argv)
    out = second(a.cases)
    (a.out / "second_round.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(json.dumps({k: out[k] for k in ("by_modality", "scenes_without_anything", "links_that_exist")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
