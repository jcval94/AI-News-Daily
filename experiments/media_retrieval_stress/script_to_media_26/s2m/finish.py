"""Segunda pasada: baja lo que la revisión eligió a mano. Todo queda con origin=manual y no suma al resultado automático.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.finish --scenes s15 --out CARPETA_CON_CASOS

Lee review/manual.json. Cada entrada trae scene_id, modality, why y una de dos formas de señalar el archivo:
  candidate_id                     algo que el buscador ya había encontrado
  provider + query + title         una búsqueda nueva, hecha por una persona o por Claude
  provider + query + explore       solo anota qué hay, sin bajar nada
  derive_from (audio)              saca el sonido de un clip de video ya recuperado; queda como dependiente, no como otra fuente
  candidate_id + restore           repone un archivo que se perdió por un fallo mío; no cuenta como elección manual
in_s y out_s son opcionales: si faltan, el segmento lo elige la máquina.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from . import av, rights
from .run_case import HERE, Case, check_audio, save
from .search import NOT_AUTHENTIC, _cached, lexical
from .web import Web


def find(case: Case, entry: dict) -> dict:
    if entry.get("candidate_id"):
        for rows in case.state["candidates"].values():
            for c in rows:
                if c["candidate_id"] == entry["candidate_id"] and c["modality"] == entry["modality"]:
                    return {**c, "origin": "manual"}
        raise LookupError("ese candidato no está en los resultados")
    rows, _ = _cached(case.web, entry["provider"], entry["query"], entry["modality"], 20, case.config["archive_trusted_collections"])
    case.state["queries"].append({"scene_id": entry["scene_id"], "strategy": "M", "modality": entry["modality"], "provider": entry["provider"], "query": entry["query"], "origin": "manual",
                                  "status": "ok" if rows else "empty", "count": len(rows), "seconds": 0})
    hit = next((r for r in rows if entry["title"].lower() in r["title"].lower()), None)
    if not hit:
        raise LookupError("la búsqueda no trajo ese título; llegaron: " + " | ".join(r["title"][:50] for r in rows[:8]))
    trusted = set(case.config["archive_trusted_collections"]) | {"radio-aporee-maps"}
    hit["rights"] = rights.assess(hit, case.scene["underlying_ip"] and not entry.get("contextual"), bool(trusted & set(hit.get("collections") or [])))
    return {**hit, "query": entry["query"], "strategy": "M", "origin": "manual", "candidate_id": f"{hit['provider']}:{hit['provider_asset_id']}", "identity_in_text": lexical(case.scene, hit)[0],
            "declared_not_authentic": bool(NOT_AUTHENTIC.search(hit["title"]))}


def derive(case: Case, entry: dict, ears) -> dict:
    """El sonido propio de un clip recuperado. Hereda autor, licencia y derechos del video."""
    video = next(x for x in case.state["assets"] if x["asset_id"] == entry["derive_from"])
    number = max([int(x["asset_id"][-2:]) for x in case.state["assets"] if x["modality"] == "audio"] or [0]) + 1
    asset = {**{k: video.get(k) for k in ("candidate_id", "scene_id", "provider", "identity_in_text", "title", "description", "creator", "date", "source_url", "license_raw", "license_url", "credit", "restrictions",
                                          "rights", "media_url")},
             "asset_id": f"{entry['scene_id']}-a{number:02d}", "modality": "audio", "found_by": "M", "query": None, "origin": "manual", "derived_from": video["asset_id"], "state": "CANDIDATE", "seconds": 0}
    check_audio(case.folder / video["file"], case.folder, asset, case.scene, ears, case.config)
    seg, start = asset["segment"], video["segment"]["in_s"]
    seg.update(in_s=round(start + seg["in_s"], 2), out_s=round(start + seg["out_s"], 2), chosen_by="manual")
    seg["after_first_30s"] = seg["in_s"] > 30
    if asset["technical"]["silent"]:
        raise ValueError("el clip no trae sonido aprovechable")
    asset.update(state="TECHNICALLY_VALID", bytes=0, sha256=hashlib.sha256((case.folder / asset["file"]).read_bytes()).hexdigest())
    case.state["assets"].append(asset)
    case.state["picks"].setdefault("M:audio", []).append(asset["asset_id"])
    return asset


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenes", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--no-models", action="store_true")
    a = p.parse_args(argv)
    config = json.loads((HERE / "config.json").read_text("utf-8"))
    scenes = {s["scene_id"]: s for s in json.loads((HERE / "input/media_requests.json").read_text("utf-8"))["scenes"]}
    wanted = json.loads((HERE / "review/manual.json").read_text("utf-8"))["entries"]
    eyes = ears = None
    if not a.no_models and any(not e.get("explore") for e in wanted if e["scene_id"] in a.scenes.split(",")):
        from .models import Ears, Eyes
        eyes, ears = Eyes(), Ears()
    for sid in a.scenes.split(","):
        web = Web(a.out / "cache", config["seconds_between_requests"])
        case = Case(scenes[sid], config, a.out, web, False)
        log = case.state.setdefault("manual_log", [])
        for entry in [e for e in wanted if e["scene_id"] == sid]:
            key = json.dumps({k: entry.get(k) for k in ("candidate_id", "title", "modality", "provider", "query", "explore", "in_s", "out_s", "restore", "derive_from")}, sort_keys=True)
            if any(x["key"] == key and x["ok"] for x in log):
                continue
            note = {"key": key, "ok": False, "why": entry["why"]}
            try:
                if entry.get("explore"):
                    rows, _ = _cached(web, entry["provider"], entry["query"], entry["modality"], 20, config["archive_trusted_collections"])
                    trusted = set(config["archive_trusted_collections"]) | {"radio-aporee-maps"}
                    for r in rows:
                        r["rights"] = rights.assess(r, False, bool(trusted & set(r.get("collections") or [])))
                    case.state.setdefault("explored", []).append({"provider": entry["provider"], "query": entry["query"], "modality": entry["modality"], "rows": rows})
                    case.state["queries"].append({"scene_id": sid, "strategy": "M", "modality": entry["modality"], "provider": entry["provider"], "query": entry["query"], "origin": "manual",
                                                  "status": "ok" if rows else "empty", "count": len(rows), "seconds": 0})
                    note.update(ok=True, found=len(rows))
                    log.append(note)
                    save(case.path, case.state)
                    continue
                if entry.get("derive_from"):
                    note.update(ok=True, asset_id=derive(case, entry, ears)["asset_id"])
                    log.append(note)
                    save(case.path, case.state)
                    continue
                cand = find(case, entry)
                if cand["rights"]["status"] != "eligible":
                    raise PermissionError("derechos: " + cand["rights"]["reason"])
                same = next((x for x in case.state["assets"] if x["candidate_id"] == cand["candidate_id"] and x["modality"] == cand["modality"]), None)
                order = list(case.state["assets"])
                if same:
                    case.state["assets"].remove(same)
                case.keep_raw, case.reserved = True, order
                asset = case.acquire(cand, eyes, ears)
                case.state["assets"].remove(asset)
                raw, temporary = asset.pop("_raw", None), asset["asset_id"]
                if asset["state"] != "TECHNICALLY_VALID":
                    case.state["assets"] = order
                    raise RuntimeError(asset.get("error") or asset["state"])
                number = max([int(x["asset_id"][-2:]) for x in order if x["modality"] == cand["modality"]] or [0]) + 1
                asset["asset_id"] = same["asset_id"] if same else f"{sid}-{cand['modality'][0]}{number:02d}"
                for field in ("file", "sheet"):
                    if asset.get(field):
                        path = case.folder / asset[field]
                        path = path.replace(path.with_name(path.name.replace(temporary, asset["asset_id"])))
                        asset[field] = f"{path.parent.name}/{path.name}"
                if entry.get("in_s") is not None and asset["modality"] != "image":
                    asset["segment"] = {"in_s": entry["in_s"], "out_s": entry["out_s"], "duration_s": round(entry["out_s"] - entry["in_s"], 2), "after_first_30s": entry["in_s"] > 30, "chosen_by": "manual"}
                    if asset["modality"] == "audio":
                        av.export_audio(Path(raw), entry["in_s"], asset["segment"]["duration_s"], case.folder / asset["file"])
                        level = av.loudness(case.folder / asset["file"])
                        asset["technical"].update({k: level[k] for k in ("lufs", "lra", "true_peak_db", "flat_factor", "silence_s")})
                        av.spectrogram(case.folder / asset["file"], case.folder / asset["sheet"])
                if asset["modality"] == "video":
                    clip = case.folder / "media" / f"{asset['asset_id']}.mp4"
                    av.export_clip(Path(raw), asset["segment"]["in_s"], asset["segment"]["duration_s"], clip)
                    asset["clip"] = {"file": f"media/{clip.name}", "bytes": clip.stat().st_size, **av.decode_clip(clip)}
                    asset["file"] = asset["clip"]["file"]
                Path(raw).unlink(missing_ok=True)
                if same:                       # ya lo había bajado la máquina: conserva su identificador y su origen, y se anota quién lo rescató
                    asset.update({k: same[k] for k in ("found_by", "query", "origin")})
                    if not entry.get("restore"):
                        asset["rescued_by"] = "manual"
                    elif same.get("rescued_by"):
                        asset["rescued_by"] = same["rescued_by"]
                    case.state["assets"] = [asset if x is same else x for x in order]
                else:
                    asset["origin"] = "manual"
                    case.state["assets"] = order + [asset]
                picked = case.state["picks"].setdefault(f"M:{cand['modality']}", [])
                if asset["asset_id"] not in picked and not entry.get("restore"):
                    picked.append(asset["asset_id"])
                note.update(ok=True, asset_id=asset["asset_id"])
            except Exception as error:
                note["error"] = f"{type(error).__name__}: {error}"[:500]
            log.append(note)
            print(sid, note, flush=True)
            save(case.path, case.state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
