"""Arma la galería. Con --embed queda un solo archivo que se abre en el teléfono.

    python -m experiments.media_retrieval_stress.script_to_media_26.gallery.make --cases CASOS --generated CARPETA --out SALIDA [--embed]
"""
from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from ..s2m.build import HERE, build, credit, read, small

WHY = {"sin_candidatos": "Ningún proveedor devolvió candidatos.", "ninguno_nombra_la_identidad": "Hubo resultados, pero ninguno nombra lo que pide la escena.",
       "sin_derechos_claros": "Existe, pero sin una licencia abierta comprobada.", "descarga_o_decodificacion": "Se encontró, pero no se pudo bajar o abrir.",
       "no_paso_la_verificacion": "Lo descargado no corresponde a la frase."}
READ = """DEL GUION AL MEDIO · 26 casos

1. Descomprime la carpeta completa en una computadora.
2. Abre index.html con Chrome, Edge, Firefox o Safari.
3. Califica. Tus notas se guardan en ese navegador; usa Exportar para llevártelas.

CREDITOS.csv trae el autor, la licencia y el enlace de cada archivo. Las licencias CC BY y CC BY-SA piden dar crédito,
y CC BY-SA pide además compartir la obra derivada con la misma licencia.
Los archivos de "originales" son ilustraciones y sonidos hechos en el laboratorio, no material de archivo.
Ningún audio ha sido escuchado por una persona todavía.
"""
READS = {"sola": "Se entiende sin explicación.", "rotulo": "Necesita un rótulo o contexto."}
MIME = {".jpg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4", ".mp3": "audio/mpeg"}


def light(source: Path, folder: Path) -> Path:
    """Copia reducida para la versión de un solo archivo. El ZIP lleva los archivos completos."""
    out = folder / (source.stem + ("-hoja" if source.parent.name == "sheets" else "") + {".mp4": ".mp4", ".mp3": ".mp3"}.get(source.suffix, ".jpg"))
    if out.exists():
        return out
    if source.suffix == ".mp4":
        args = ["-vf", "scale='if(gt(iw,ih),-2,min(400,iw))':'if(gt(iw,ih),min(400,ih),-2)',scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-maxrate", "450k", "-bufsize", "900k",
                "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart"]
    elif source.suffix == ".mp3":
        args = ["-c:a", "libmp3lame", "-b:a", "80k"]
    else:
        with Image.open(source) as im:
            im = im.convert("RGB")
            im.thumbnail((860, 860))
            im.save(out, quality=72)
        return out
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(source), *args, str(out)], check=True, timeout=300)
    return out


def describe(a: dict, need: dict | None, picks: dict, view: dict | None) -> dict:
    t, s = a.get("technical") or {}, a.get("semantic_auto") or {}
    size = f"{t['width']}×{t['height']}" if t.get("width") else None
    audio = f"{t.get('sample_rate_hz', 0) / 1000:g} kHz, {t.get('channels')} canal{'es' if (t.get('channels') or 0) > 1 else ''}, {t.get('lufs')} LUFS, sin escucha humana" if a["modality"] == "audio" else None
    return {"id": a["asset_id"], "modality": a["modality"], "title": a.get("title") or "Sin título", "verdict": (need or {}).get("coverage") or a["verdict"], "status": a["status"], "provider": a["provider"], "creator": a.get("creator"),
            "license": a["rights"]["license"], "url": a.get("source_url"), "file": f"{a['folder']}/{a['file']}", "sheet": f"{a['folder']}/{a['sheet']}" if a.get("sheet") else None,
            "segment": [a["segment"]["in_s"], a["segment"]["out_s"]] if a.get("segment") else None, "size": size, "audio": audio, "low": small(a),
            "auto": f"puntaje automático {s['score']:.2f}" if s.get("score") is not None else None, "cost": f"{a.get('seconds', 0):.0f} s, $0" + (", elegido a mano" if a["origin"] == "manual" or a["selected_by"] not in ("D", "E") else ", elegido por la máquina"),
            "derived": a.get("derived_from"), "why": (a.get("review") or {}).get("why"), "view": f"{READS[view['reads']]} {view['note']}" if view else None, "phrase": (need or {}).get("phrase"), "enter": (need or {}).get("enter_s"), "strategies": [k[0] for k, v in picks.items() if a["asset_id"] in v]}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--generated", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--embed", action="store_true")
    p.add_argument("--zip", type=Path, help="además, un ZIP con la galería, los medios y los créditos")
    a = p.parse_args(argv)
    data = build(a.cases)
    script = {s["id"].split(":")[1]: s for s in read(HERE / "input/script.json")["scenes"]}
    plans = {s["scene_id"]: s for s in read(HERE / "input/media_requests.json")["scenes"]}
    rules = {s["scene_id"]: s for s in read(HERE / "oracle/constraints.json")["scenes"]}
    views = read(HERE / "review/first_viewer.json", {"assets": {}})["assets"]
    small_copies = Path(tempfile.mkdtemp()) if a.embed else None
    generated = read(a.generated / "manifest.json", {"assets": []})["assets"]
    a.out.mkdir(parents=True, exist_ok=True)
    scenes, needs = [], {n["asset_id"]: n for n in data["placements"]}
    for i, (sid, plan) in enumerate(plans.items(), 1):
        case = read(a.cases / sid / "case.json") or {"picks": {}, "candidates": {}}
        searched = bool(case["candidates"])
        mine = [describe(x, needs.get(x["asset_id"]), case["picks"], views.get(x["asset_id"])) for x in data["assets"] if x["scene_id"] == sid and x["asset_id"] in needs]
        mine.sort(key=lambda x: (x["enter"] is None, x["enter"] or 0, x["verdict"] != "exact"))
        for g in generated:
            if g["scene_id"] == sid:
                mine.append({"id": g["asset_id"], "modality": g["modality"], "title": g["title"], "verdict": "generated", "status": "GENERATED", "provider": "generado aquí", "creator": None, "license": g["license"],
                             "url": None, "file": f"originales/{g['file']}", "why": g["note"], "strategies": ["E"]})
        wrong = [{"title": x["title"], "url": x.get("source_url"), "modality": x["modality"], "provider": x["provider"], "reason": x["review"]["why"]} for x in data["assets"]
                 if x["scene_id"] == sid and x["selected_by"] in ("D", "E") and x["origin"] == "automatic" and x["verdict"] == "reject"]
        gaps = [f for f in data["failures"] if f["scene_id"] == sid] if searched else [n for n in data["needs"] if n["scene_id"] == sid]
        refs, seen = [], set()
        for rows in case["candidates"].values():
            for c in rows:
                if c["identity_in_text"] and c["rights"]["status"] != "eligible" and c["candidate_id"] not in seen and len(refs) < 8:
                    seen.add(c["candidate_id"])
                    refs.append({"title": c["title"], "url": c["source_url"], "modality": c["modality"], "provider": c["provider"], "reason": c["rights"]["reason"]})
        real = [x for x in mine if x["verdict"] != "generated"]
        exact = sum(x["verdict"] == "exact" for x in real)
        result = "Todavía no se ha buscado." if not searched else f"{len(real)} de 5 recursos útiles, {exact} exactos." if real else "Nada útil con licencia abierta."
        rule = rules[sid]
        scenes.append({"id": sid, "number": i, "name": rule["jc_name"], "narration": script[sid]["narration"], "expected": rule["exact_if"]["image"] + " " + rule["exact_if"]["video"], "understood": plan["planner"]["interpretation"],
                       "fact": rule["factual_note"], "result": result, "searched": searched, "assets": mine, "references": refs, "wrong": wrong,
                       "missing": [{"modality": m["modality"], "phrase": m["phrase"], "alternative": m["alternative"].rstrip("."), "reason": WHY.get(m.get("reason"), "")} for m in gaps]})
    done = sum(s["searched"] for s in scenes)
    lead = (f"{done} de 26 casos buscados con red. " if done else "Todavía sin búsquedas con red: los 26 casos están pendientes. ") + "Aquí puedes ver, escuchar y calificar cada recurso. Ningún audio ha sido escuchado por una persona: esa parte te toca a ti."
    if a.embed:
        lead += " Esta versión de un solo archivo trae copias reducidas; el ZIP lleva las completas."
    if generated:
        lead += f" Hay {len(generated)} originales hechos en el laboratorio; no cuentan como recuperados."
    payload = {"build": read(HERE / "FREEZE.json")["sha256"]["input/script.json"][:12], "lead": lead, "table": data["metrics"]["by_modality"], "strategies": data["metrics"]["by_strategy"] if done else {}, "scenes": scenes}
    for s in scenes:
        for x in s["assets"]:
            for key in ("file", "sheet"):
                if not x.get(key):
                    continue
                source = a.generated / x[key].split("/", 1)[1] if x[key].startswith("originales/") else a.cases / x[key].split("/", 1)[1]
                if a.embed:
                    source = light(source, small_copies)
                    x[key] = f"data:{MIME[source.suffix]};base64," + base64.b64encode(source.read_bytes()).decode()
                else:
                    target = a.out / x[key]
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(source, target)
    text = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    (a.out / "index.html").write_text((HERE / "gallery/template.html").read_text("utf-8").replace("/*DATA*/", text), "utf-8")
    if a.zip:
        shown = {x["id"] for s in scenes for x in s["assets"]}
        lines = ["recurso,caso,uso,credito"]
        for x in data["assets"]:
            if x["asset_id"] in shown:
                need = needs.get(x["asset_id"])
                lines.append(",".join('"' + str(v).replace('"', "'") + '"' for v in (x["asset_id"], x["scene_id"], x["verdict"] + (f" para «{need['phrase']}»" if need else ""), credit(x))))
        (a.out / "CREDITOS.csv").write_text("\n".join(lines) + "\n", "utf-8-sig")
        (a.out / "LEEME.txt").write_text(READ, "utf-8")
        a.zip.unlink(missing_ok=True)
        with zipfile.ZipFile(a.zip, "w", zipfile.ZIP_STORED) as z:
            for f in sorted(a.out.rglob("*")):
                if f.is_file():
                    z.write(f, "Del guion al medio/" + f.relative_to(a.out).as_posix())
    if small_copies:
        shutil.rmtree(small_copies, ignore_errors=True)
    print(f"galería con {sum(len(s['assets']) for s in scenes)} recursos en {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
