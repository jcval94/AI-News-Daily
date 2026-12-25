"""Pasa lo colocado por la biblioteca (T12) y el exportador (T13) de producción, sin modificarlos y sin conceder permisos.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.library --cases CASOS --out results

Solo imagen y video: T12 no lee audio, y T13 se alimenta de T12. El paquete se arma en una carpeta temporal y se descarta;
queda results/library.json con lo que respondió cada uno.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from pipeline.editing_library import build_library
from pipeline.export_video_contract import export

from .build import HERE, build, read
from .second import second


def episode(data: dict, cases: Path, folder: Path) -> tuple[Path, Path]:
    """Un episodio de prueba con los formatos que ya leen T12 y T13."""
    script, plans = read(HERE / "input/script.json"), {m["moment_id"]: m for s in read(HERE / "input/media_requests.json")["scenes"] for m in s["moments"]}
    by_id = {a["asset_id"]: a for a in data["assets"]}
    ep = folder / "episodio"
    (ep / "media").mkdir(parents=True)
    manifest, credits, timeline = [], [], []
    for scene in script["scenes"]:
        zero = scene["times"]["estimated"][0]
        for p in [p for p in data["placements"] if p["scene_id"] == scene["id"].split(":")[1] and p["modality"] != "audio"]:
            a, m = by_id[p["asset_id"]], plans[p["moment_id"]]
            source = cases / p["scene_id"] / a["file"]
            name, cue = f"media/{source.name}", f"s2m26:{a['asset_id']}"
            shutil.copy(source, ep / name)
            clip = a.get("segment", {}).get("duration_s")
            length = round(min(m["duration_s"], clip or m["duration_s"], scene["times"]["estimated"][1] - m["enter_s"]), 2)
            public = a["rights"]["license"].startswith("Public domain")
            row = {"file": name, "provider": a["provider"], "license": "Public domain" if public else a["rights"]["license"], "source_url": a["source_url"], "creator": a.get("creator") or "",
                   "requires_attribution": bool(a["rights"]["attribution"]) and not public}
            manifest.append({**row, "license_valid": a["axes"]["rights"] == "eligible", "provider_asset_id": a["candidate_id"],
                             "media_provenance": {"relation": p["coverage"], "source_asset_id": a["candidate_id"]}})
            credits.append(row)
            timeline.append({"cue_id": cue, "start_seconds": m["enter_s"], "end_seconds": m["enter_s"] + length, "media": {"file": name}, "script_anchor": {"excerpt": m["phrase"]}, "director": {"visual_role": "context"}})
            scene["cues"].append({"id": cue, "role": "context", "required": False, "purpose": m["phrase"], "claims": [], "alternative_cue_id": None, "offset_s": round(m["enter_s"] - zero, 3), "duration_s": length})
    for name, value in (("manifest.json", manifest), ("credits.json", {"entries": credits}), ("edit_manifest.json", {"episode_date": "2026-12-25", "timeline": timeline})):
        (ep / name).write_text(json.dumps(value, ensure_ascii=False), "utf-8")
    target = folder / "script.json"
    target.write_text(json.dumps(script, ensure_ascii=False), "utf-8")
    return ep, target


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--out", type=Path, default=HERE / "results")
    p.add_argument("--second", action="store_true", help="usa lo entregado en la segunda ronda y escribe library_second.json")
    a = p.parse_args(argv)
    data = build(a.cases)
    if a.second:
        moments = {s["scene_id"]: [m["moment_id"] for m in s["moments"]] for s in read(HERE / "input/media_requests.json")["scenes"]}
        data["placements"] = [{"scene_id": s["scene_id"], "asset_id": f["asset_id"], "modality": f["modality"], "moment_id": moments[s["scene_id"]][f["moment"] - 1], "coverage": "exact" if f["level"] == "exacto" else "contextual"}
                              for s in second(a.cases, data=data)["scenes"] for f in s["files"]]
    with tempfile.TemporaryDirectory() as tmp:
        ep, script = episode(data, a.cases, Path(tmp))
        library = build_library(ep)
        report = export(ep, script, Path(tmp) / "paquete")      # sin archivo de decisiones: nadie ha dado permiso
        out = {"schema_version": 1, "note": "T12 y T13 de producción, sin cambios. Nadie ha autorizado ningún recurso, así que T13 no entrega ninguno como listo.",
               "t12": {"cues": library["summary"]["cues"], "status": library["summary"]["status"], "decoded_files": library["summary"]["verified_physical_files"], "problems": library["summary"]["problems"]},
               "t13": {"package_valid": True, "status": Counter(c["status"] for c in report["cues"]), "problems": Counter(x for c in report["cues"] for x in c["problems"]), "script_sha256": hashlib.sha256(script.read_bytes()).hexdigest()},
               "cues": [{"asset_id": c["cue_id"].split(":")[1], "t12": c["status"], "problems": c["problems"]} for c in library["cues"]]}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / ("library_second.json" if a.second else "library.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(json.dumps({k: out[k] for k in ("t12", "t13")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
