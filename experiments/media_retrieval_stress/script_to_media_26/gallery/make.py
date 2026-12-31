"""Arma la galería. Con --embed queda un solo archivo que se abre en el teléfono.

    python -m experiments.media_retrieval_stress.script_to_media_26.gallery.make --cases CASOS --out SALIDA [--embed]
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from ..s2m.build import HERE, build, credit, read, small
from ..s2m.second import second

READ = """DEL GUION AL MEDIO · 26 casos

1. Descomprime la carpeta completa en una computadora.
2. Abre index.html con Chrome, Edge, Firefox o Safari.
3. Califica. Tus notas se guardan en ese navegador; usa Exportar para llevártelas.

CREDITOS.csv trae el autor, la licencia y el enlace de cada archivo. Las licencias CC BY y CC BY-SA piden dar crédito,
y CC BY-SA pide además compartir la obra derivada con la misma licencia.
ENLACES.csv trae lo que solo existe en línea: el minuto, el dueño y cómo pedirlo. Nada de eso viene descargado.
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
    why = re.split(r"(?<=[a-záéíóúñ0-9»)]{3})\.\s+(?=[A-ZÁÉÍÓÚÑ¿«])", (a.get("review") or {}).get("why") or "")
    why = [x for x in why if x]
    size = f"{t['width']}×{t['height']}" if t.get("width") else None
    audio = f"{t.get('sample_rate_hz', 0) / 1000:g} kHz, {t.get('channels')} canal{'es' if (t.get('channels') or 0) > 1 else ''}, {t.get('lufs')} LUFS, sin escucha humana" if a["modality"] == "audio" else None
    return {"id": a["asset_id"], "modality": a["modality"], "title": why[0].rstrip(".") if why else a.get("title") or "Sin título", "file_title": (a.get("title") or "").removeprefix("File:"), "verdict": need["level"], "detail": need.get("detail"), "new": need["new"], "muted": a.get("muted"), "status": a["status"], "provider": a["provider"], "creator": a.get("creator"),
            "license": a["rights"]["license"], "url": a.get("source_url"), "file": f"{a['folder']}/{a['file']}", "sheet": f"{a['folder']}/{a['sheet']}" if a.get("sheet") else None,
            "segment": [a["segment"]["in_s"], a["segment"]["out_s"]] if a.get("segment") else None, "size": size, "audio": audio, "low": small(a),
            "auto": f"puntaje automático {s['score']:.2f}" if s.get("score") is not None else None, "cost": "encontrado por el programa" if need["found_by_name"] or a["origin"] == "automatic" and a["selected_by"] in ("D", "E") else "elegido a mano",
            "derived": a.get("derived_from"), "why": None if need.get("detail") else ". ".join(why[1:]) or None, "view": f"{READS[view['reads']]} {view['note']}" if view else None, "phrase": (need or {}).get("phrase"), "enter": (need or {}).get("enter_s"), "strategies": [k[0] for k, v in picks.items() if a["asset_id"] in v]}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--embed", action="store_true")
    p.add_argument("--zip", type=Path, help="además, un ZIP con la galería, los medios y los créditos")
    a = p.parse_args(argv)
    data = build(a.cases)
    script = {s["id"].split(":")[1]: s for s in read(HERE / "input/script.json")["scenes"]}
    rules = {s["scene_id"]: s for s in read(HERE / "oracle/constraints.json")["scenes"]}
    views = read(HERE / "review/first_viewer.json", {"assets": {}})["assets"]
    small_copies = Path(tempfile.mkdtemp()) if a.embed else None
    a.out.mkdir(parents=True, exist_ok=True)
    final, scenes = second(a.cases, data=data), []
    needs, by_id = {f["asset_id"]: f for s in final["scenes"] for f in s["files"]}, {x["asset_id"]: x for x in data["assets"]}
    for i, s in enumerate(final["scenes"], 1):
        sid, picks = s["scene_id"], read(a.cases / s["scene_id"] / "case.json")["picks"]
        mine = [describe(by_id[f["asset_id"]], f, picks, views.get(f["asset_id"])) for f in s["files"]]
        mine.sort(key=lambda x: (x["enter"], x["verdict"] != "exacto"))
        rule = rules[sid]
        scenes.append({"id": sid, "number": i, "name": rule["jc_name"], "narration": script[sid]["narration"], "fact": None if "cases/" in (rule["factual_note"] or "") else rule["factual_note"], "assets": mine, "links": s["links"], "empty": s["empty"], "advice": s["advice"],
                       "removed": [by_id[x]["title"].removeprefix("File:") for x in s["removed"]]})
    lead = ("Segunda ronda, con otra regla: aparece la cosa misma, como archivo o como enlace con su minuto, o el hueco queda vacío. Quité los sustitutos. "
            "Ningún audio ha sido escuchado por una persona: esa parte te toca a ti.")
    if a.embed:
        lead += " Esta versión de un solo archivo trae copias reducidas; el ZIP lleva las completas."
    payload = {"build": read(HERE / "FREEZE.json")["sha256"]["input/script.json"][:12], "lead": lead, "table": final["by_modality"], "scenes": scenes}
    for s in scenes:
        for x in s["assets"]:
            for key in ("file", "sheet"):
                if not x.get(key):
                    continue
                source = a.cases / x[key].split("/", 1)[1]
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
                need = needs[x["asset_id"]]
                lines.append(",".join('"' + str(v).replace('"', "'") + '"' for v in (x["asset_id"], x["scene_id"], f"{need['level']} para «{need['phrase']}»", credit(x))))
        web = ["caso,modalidad,frase,nivel,que es,minuto,dueño,licencia,como usarlo,lo vi,enlace"]
        for s in scenes:
            for x in s["links"]:
                at = "; ".join(f"{t // 60}:{t % 60:02d} {what}" for t, what in x.get("minutes", []))
                web.append(",".join('"' + str(v).replace('"', "'") + '"' for v in (s["name"], x["modality"], x["phrase"], x["level"], x["what"], at, x["owner"], x["license"], x["how"], x["seen"] or "no", x["url"])))
        (a.out / "ENLACES.csv").write_text("\n".join(web) + "\n", "utf-8-sig")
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
